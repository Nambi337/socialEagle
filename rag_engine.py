import json
import re
from pathlib import Path
from dotenv import load_dotenv
import networkx as nx
from openai import OpenAI
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()

VECTOR_DIR = Path("vector_store")
KG_PATH = Path("kg_store/agri_graph.json")

client = OpenAI()


class HybridRAGEngine:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        self.vector_store = FAISS.load_local(
            str(VECTOR_DIR),
            self.embeddings,
            allow_dangerous_deserialization=True,
        )
        raw_graph = json.loads(KG_PATH.read_text(encoding="utf-8"))
        self.graph: nx.DiGraph = nx.node_link_graph(raw_graph)

    def retrieve_vector(self, query: str, top_k: int = 4) -> list[dict]:
        """Standard semantic vector retrieval from FAISS."""
        docs = self.vector_store.similarity_search_with_score(query, k=top_k)
        results = []
        for doc, score in docs:
            results.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": round(float(score), 4),
            })
        return results

    def retrieve_kg(self, query: str, max_triples: int = 15) -> list[str]:
        """Lightweight entity-matching + 1-hop neighborhood traversal on NetworkX."""
        # Extract meaningful keywords (>2 chars, lowercase)
        stopwords = {
            "the", "and", "for", "with", "that", "this", "what", "who", "how",
            "are", "under", "scheme", "schemes", "tamil", "nadu", "paddy", "from",
        }
        tokens = [
            w for w in re.findall(r"[a-zA-Z0-9]+", query.lower())
            if len(w) > 2 and w not in stopwords
        ]
        if not tokens:
            return []

        # Score graph nodes by token overlap
        matched_nodes = []
        for node in self.graph.nodes():
            node_lower = str(node).lower()
            overlap = sum(1 for t in tokens if t in node_lower)
            if overlap > 0:
                matched_nodes.append((node, overlap))

        matched_nodes.sort(key=lambda x: x[1], reverse=True)
        top_nodes = [n for n, _ in matched_nodes[:6]]

        triples = []
        seen = set()
        for node in top_nodes:
            # Outgoing edges: node -> neighbor
            for neighbor in self.graph.successors(node):
                rel = self.graph[node][neighbor].get("relation", "RELATED_TO")
                fact = f"({node}) --[{rel}]--> ({neighbor})"
                if fact not in seen:
                    seen.add(fact)
                    triples.append(fact)

            # Incoming edges: predecessor -> node
            for pred in self.graph.predecessors(node):
                rel = self.graph[pred][node].get("relation", "RELATED_TO")
                fact = f"({pred}) --[{rel}]--> ({node})"
                if fact not in seen:
                    seen.add(fact)
                    triples.append(fact)

            if len(triples) >= max_triples:
                break

        return triples[:max_triples]

    def answer_query(
        self,
        question: str,
        use_vector: bool = True,
        use_kg: bool = True,
        top_k: int = 4,
    ) -> dict:
        """Run Hybrid RAG pipeline and return answer + inspected sources."""
        vector_results = self.retrieve_vector(question, top_k) if use_vector else []
        kg_triples = self.retrieve_kg(question) if use_kg else []

        # Build fused context block
        context_parts = []
        if vector_results:
            chunks_text = "\n\n---\n".join(
                [f"[Chunk {i+1}]: {r['content']}" for i, r in enumerate(vector_results)]
            )
            context_parts.append(f"### Vector Document Excerpts\n{chunks_text}")

        if kg_triples:
            kg_text = "\n".join([f"- {t}" for t in kg_triples])
            context_parts.append(f"### Knowledge Graph Facts (Entity-Relation Triples)\n{kg_text}")

        if not context_parts:
            return {
                "answer": "Both Vector Retrieval and Knowledge Graph enrichment are turned off. Please enable at least one retrieval mode in the sidebar.",
                "vector_chunks": [],
                "kg_triples": [],
            }

        full_context = "\n\n".join(context_parts)

        system_prompt = """You are a helpful assistant specializing in Tamil Nadu Paddy Agricultural Schemes (TNAU Agritech Portal).
Answer the user's question strictly using the provided context (Vector Document Excerpts and/or Knowledge Graph Facts).
- Clearly mention scheme names, subsidies/incentives, eligibility rules, and implementing officials when present.
- If the context does not contain the answer, say you do not have that information in the retrieved data. Do not fabricate details."""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Context:\n{full_context}\n\nQuestion: {question}"},
            ],
            temperature=0.2,
        )

        return {
            "answer": response.choices[0].message.content,
            "vector_chunks": vector_results,
            "kg_triples": kg_triples,
        }


if __name__ == "__main__":
    # Quick terminal test
    engine = HybridRAGEngine()
    res = engine.answer_query("Who implements the paddy seed subsidy scheme?", use_vector=True, use_kg=True)
    print("\nANSWER:\n", res["answer"])
    print("\nKG TRIPLES:\n", "\n".join(res["kg_triples"]))