import os
import tempfile
import streamlit as st
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate

# Load environment variables from .env (including OPENAI_API_KEY)
load_dotenv(override=True)

st.set_page_config(page_title="Multi-PDF RAG with Sources", page_icon="📚", layout="centered")
st.title("📚 Multi-PDF RAG App with Sources")
st.caption("Upload multiple PDFs, index them into a single FAISS vector store, and ask questions with exact file and page citations.")

# Verify API key is available
if not os.getenv("OPENAI_API_KEY"):
    st.error("OPENAI_API_KEY not found. Add it to your .env file or environment variables.")
    st.stop()

# Initialize session state
if "store" not in st.session_state:
    st.session_state.store = None
if "uploaded_names" not in st.session_state:
    st.session_state.uploaded_names = []
if "chunk_count" not in st.session_state:
    st.session_state.chunk_count = 0

# Step 1: Upload multiple PDFs at once
files = st.file_uploader(
    "Upload one or more PDF files",
    type="pdf",
    accept_multiple_files=True,
)

# Detect if the uploaded file list changed
current_names = sorted([f.name for f in files]) if files else []
if files and (st.session_state.store is None or current_names != st.session_state.uploaded_names):
    with st.spinner("Reading, chunking, and embedding PDFs into FAISS..."):
        all_docs = []
        for f in files:
            # Save uploaded file temporarily so PyPDFLoader can read it
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(f.getvalue())
                tmp_path = tmp_file.name

            try:
                loader = PyPDFLoader(tmp_path)
                docs = loader.load()
                # Preserve original filename instead of temp path
                for d in docs:
                    d.metadata["source"] = f.name
                all_docs.extend(docs)
            finally:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)

        # Split into overlapping chunks while preserving metadata (source & page)
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
        )
        chunks = splitter.split_documents(all_docs)

        # Embed all chunks into one FAISS vector database
        embeddings = OpenAIEmbeddings()
        st.session_state.store = FAISS.from_documents(chunks, embeddings)
        st.session_state.uploaded_names = current_names
        st.session_state.chunk_count = len(chunks)

# Show indexing summary
if st.session_state.store is not None:
    st.info(f"**Uploaded:** {', '.join(st.session_state.uploaded_names)}")
    st.success(f"Indexed {st.session_state.chunk_count} chunks.")

    # Step 2: Ask questions across all uploaded documents
    question = st.text_input("Ask a question across your uploaded PDFs:")

    if question:
        with st.spinner("Searching documents and generating answer..."):
            retriever = st.session_state.store.as_retriever(search_kwargs={"k": 4})
            docs = retriever.invoke(question)

            # Build context block with explicit source labels for the LLM
            context_parts = []
            for d in docs:
                source_name = d.metadata.get("source", "unknown.pdf")
                # PyPDFLoader uses 0-indexed page numbers; add 1 for human-readable display
                page_num = d.metadata.get("page", 0) + 1
                context_parts.append(f"[Source: {source_name}, page {page_num}]\n{d.page_content}")

            context_text = "\n\n---\n\n".join(context_parts)

            prompt = ChatPromptTemplate.from_template(
                """You are a helpful assistant answering questions strictly from the provided document excerpts.
If the documents contain conflicting information, explicitly state that the documents disagree and explain both versions with their sources.
If the answer cannot be found in the context, say you could not find it in the uploaded documents.

Context:
{context}

Question: {question}

Answer:"""
            )

            llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
            chain = prompt | llm
            response = chain.invoke({"context": context_text, "question": question})

            st.markdown(f"### Answer\n{response.content}")

            # Step 3: Deduplicate and display sources from chunk metadata
            seen_sources = []
            for d in docs:
                source_name = d.metadata.get("source", "unknown.pdf")
                page_num = d.metadata.get("page", 0) + 1
                label = f"{source_name} page {page_num}"
                if label not in seen_sources:
                    seen_sources.append(label)

            st.caption("**Sources:** " + " | ".join(seen_sources))