import json
import os
from pathlib import Path
from dotenv import load_dotenv
import networkx as nx
from openai import OpenAI
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv(override=True)

MD_PATH = Path("data/tn_paddy_schemes.md")
VECTOR_DIR = Path("vector_store")
KG_PATH = Path("kg_store/agri_graph.json")

client = OpenAI()


def load_and_chunk_markdown(md_path: Path):
    """Split Markdown by headers first so schemes stay intact, then by size."""
    text = md_path.read_text(encoding="utf-8")

    headers_to_split_on = [
        ("#", "Section"),
        ("##", "Category"),
        ("###", "Scheme"),
    ]
    md_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=headers_to_split_on,
        strip_headers=False,
    )
    header_docs = md_splitter.split_text(text)

    char_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
    )
    chunks = char_splitter.split_documents(header_docs)
    return chunks


def build_faiss_index(chunks):
    """Embed chunks and persist FAISS index locally."""
    print(f"Embedding {len(chunks)} chunks into FAISS...")
    VECTOR_DIR.mkdir(parents=True, exist_ok=True)
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vector_store = FAISS.from_documents(chunks, embeddings)
    vector_store.save_local(str(VECTOR_DIR))
    print(f"FAISS index saved to {VECTOR_DIR}/")


def extract_triples_from_chunk(text: str) -> list[dict]:
    """Use LLM structured JSON output to extract Knowledge Graph triples."""
    prompt = f"""
Extract knowledge graph triples from the following Tamil Nadu agriculture scheme text.
Focus on these entity types: Scheme, Subsidy_Incentive, Eligibility_Rule, Implementing_Official, Department, Beneficiary.
Focus on these relationships: PROVIDES_SUBSIDY, HAS_ELIGIBILITY, IMPLEMENTED_BY, TARGETED_FOR, PART_OF.

Return a JSON object with a single key "triples" containing a list of objects:
{{"subject": "...", "subject_type": "...", "relation": "...", "object": "...", "object_type": "..."}}

Keep entity names concise and clean. If no clear facts exist, return {{"triples": []}}.

Text:
{text}
"""
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": "You are an expert information extraction engine."},
                {"role": "user", "content": prompt},
            ],
            temperature=0,
        )
        data = json.loads(response.choices[0].message.content)
        return data.get("triples", [])
    except Exception as e:
        print(f"Error extracting triples: {e}")
        return []


def build_knowledge_graph(chunks):
    """Build a directed NetworkX graph from extracted triples and save as JSON."""
    print("Extracting Knowledge Graph triples...")
    G = nx.DiGraph()

    for idx, doc in enumerate(chunks, start=1):
        print(f"  Processing chunk {idx}/{len(chunks)}...")
        triples = extract_triples_from_chunk(doc.page_content)
        for t in triples:
            subj = t.get("subject", "").strip()
            obj = t.get("object", "").strip()
            rel = t.get("relation", "RELATED_TO").strip().upper()
            if not subj or not obj:
                continue

            G.add_node(subj, type=t.get("subject_type", "Entity"))
            G.add_node(obj, type=t.get("object_type", "Entity"))
            G.add_edge(subj, obj, relation=rel)

    KG_PATH.parent.mkdir(parents=True, exist_ok=True)
    graph_data = nx.node_link_data(G)
    KG_PATH.write_text(json.dumps(graph_data, indent=2), encoding="utf-8")
    print(
        f"Knowledge Graph saved to {KG_PATH} "
        f"({G.number_of_nodes()} nodes, {G.number_of_edges()} edges)."
    )


if __name__ == "__main__":
    if not MD_PATH.exists():
        raise FileNotFoundError(
            f"Missing {MD_PATH}. Run 1_scrape_schemes.py first."
        )
    docs = load_and_chunk_markdown(MD_PATH)
    build_faiss_index(docs)
    build_knowledge_graph(docs)