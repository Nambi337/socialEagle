import sys
import subprocess
from pathlib import Path
from streamlit.runtime.scriptrunner_utils.script_run_context import get_script_run_ctx

if get_script_run_ctx() is None:
    subprocess.run([sys.executable, "-m", "streamlit", "run", str(Path(__file__).resolve())])
    sys.exit()

import streamlit as st
from rag_engine import HybridRAGEngine

# 1. Page Configuration
st.set_page_config(
    page_title="TN Paddy Schemes Hybrid RAG Chatbot",
    page_icon="🌾",
    layout="wide",
)

st.title("🌾 Tamil Nadu Paddy Schemes Chatbot")
st.caption("Hybrid RAG (FAISS Vector Search + NetworkX Knowledge Graph) powered by TNAU Agritech Portal data")


# 2. Load & Cache the Hybrid RAG Engine
@st.cache_resource(show_spinner="Loading FAISS vector store and Knowledge Graph...")
def load_engine():
    return HybridRAGEngine()


try:
    engine = load_engine()
except Exception as e:
    st.error(
        f"Failed to load HybridRAGEngine: {e}\n\n"
        "Make sure you have run `python 2_build_indices.py` and set `OPENAI_API_KEY` in `.env`."
    )
    st.stop()


# 3. Sidebar Controls & Toggles
with st.sidebar:
    st.header("⚙️ Hybrid RAG Controls")
    st.markdown("Toggle retrieval modes to compare standard RAG vs. Knowledge Graph-enriched answers.")

    use_vector = st.toggle("Enable Vector Retrieval (FAISS)", value=True)
    use_kg = st.toggle("Enable Knowledge Graph (NetworkX)", value=True)
    show_sources = st.toggle("Show Retrieved Sources & KG Triples", value=True)

    st.divider()

    top_k = st.slider(
        "Top-K Vector Chunks",
        min_value=1,
        max_value=8,
        value=4,
        disabled=not use_vector,
        help="Number of document chunks retrieved from FAISS.",
    )

    st.divider()
    st.subheader("📊 Graph Stats")
    st.metric("Nodes (Entities)", engine.graph.number_of_nodes())
    st.metric("Edges (Relations)", engine.graph.number_of_edges())

    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# 4. Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! Ask me anything about Tamil Nadu paddy schemes, subsidies, "
                "eligibility rules, or implementing officials. Try toggling **Vector Retrieval** "
                "and **Knowledge Graph** in the sidebar to see how each shapes the answer."
            ),
            "vector_chunks": [],
            "kg_triples": [],
        }
    ]


# Helper to render retrieved sources cleanly inside an expander
def render_sources(vector_chunks: list, kg_triples: list):
    if not vector_chunks and not kg_triples:
        return

    with st.expander("🔍 Inspect Hybrid Retrieval Context", expanded=False):
        tab_kg, tab_vec = st.tabs([
            f"Knowledge Graph Triples ({len(kg_triples)})",
            f"Vector Chunks ({len(vector_chunks)})",
        ])

        with tab_kg:
            if kg_triples:
                for triple in kg_triples:
                    st.markdown(f"- `{triple}`")
            else:
                st.info("No Knowledge Graph triples retrieved (either toggled off or no entity match).")

        with tab_vec:
            if vector_chunks:
                for idx, chunk in enumerate(vector_chunks, start=1):
                    meta = chunk.get("metadata", {})
                    score = chunk.get("score", "N/A")
                    label = meta.get("Scheme") or meta.get("Category") or f"Chunk {idx}"
                    st.markdown(f"**{idx}. {label}** *(distance score: {score})*")
                    st.code(chunk["content"], language="markdown")
            else:
                st.info("No vector chunks retrieved (Vector Retrieval toggled off).")


# 5. Render Existing Chat History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and show_sources:
            render_sources(
                msg.get("vector_chunks", []),
                msg.get("kg_triples", []),
            )


# 6. Handle New User Input
if prompt := st.chat_input("Ask about paddy schemes, subsidies, eligibility, or officials..."):
    # Append and display user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Run Hybrid RAG pipeline and display assistant response
    with st.chat_message("assistant"):
        with st.spinner("Retrieving context and generating answer..."):
            result = engine.answer_query(
                question=prompt,
                use_vector=use_vector,
                use_kg=use_kg,
                top_k=top_k,
            )

        answer = result["answer"]
        vector_chunks = result["vector_chunks"]
        kg_triples = result["kg_triples"]

        st.markdown(answer)

        if show_sources:
            render_sources(vector_chunks, kg_triples)

    # Save assistant message and metadata in session state
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "vector_chunks": vector_chunks,
        "kg_triples": kg_triples,
    })