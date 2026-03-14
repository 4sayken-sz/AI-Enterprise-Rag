# DevOps Incident Copilot

An Automated Incident Resolution Engine built with LangGraph, LangChain, and Streamlit. This Copilot uses a Hybrid RAG (Retrieval-Augmented Generation) pipeline to ingest Python codebases and historical incident logs, allowing engineers to instantly diagnose errors and query system architecture.

##  Features

* **AST Code Chunking:** Uses `tree-sitter` to parse Python code intelligently, keeping classes and functions fully intact for context.
* **Hybrid Search (RRF):** Fuses Semantic Search (ChromaDB + HuggingFace Embeddings) with Exact-Match Keyword Search (BM25) using Custom Reciprocal Rank Fusion.
* **LangGraph Orchestration:** A state-machine backend that dynamically routes user queries, synthesizes context, and prompts the LLM.
* **Local Caching:** Utilizes SQLite caching to prevent API exhaustion during redundant queries.
* **Conversational UI:** A sleek Streamlit interface for seamless engineering team interaction.

## Prerequisites

1. Python 3.9+
2. An [OpenRouter](https://openrouter.ai/) API Key (Free tier models supported, e.g., `gemma-3-12b-it` or `llama-3`).

## Installation & Setup

**1. Install Dependencies**
```bash
pip install -r requirements.txt
```

**2. Environment Variables**
Create a `.env` file in the root directory and add your OpenRouter API key:
```env
OPENROUTER_API_KEY=sk-or-v1-...
```

**3. Data Ingestion**
Parse the mock `target_system` and `incident_logs` into the local ChromaDB and BM25 indices:
```bash
python core/ingestion.py
```

**4. Run the Copilot UI**
Launch the Streamlit dashboard:
```bash
streamlit run app.py
```

## Usage

* **Architecture Queries:** Ask "What does the crawler do?" or "How does the PayloadAnalyzer test for XSS?"
* **Incident Diagnosis:** Paste a stack trace or describe a bug (e.g., "The PayloadAnalyzer threw a KeyError: 'headers'"). The Copilot will fetch historical post-mortems and output the Root Cause and Code Fix.

## Future Improvements (Roadmap)

* **True LangGraph Conditional Routing:** Upgrading the linear pipeline to use a `router_node` that intelligently directs traffic to either Vector Search (for architecture questions) or Keyword Search (for stack traces), rather than relying purely on prompt heuristics.
* **Semantic Caching:** Replacing the exact-match `SQLiteCache` with vector-based Semantic Caching (e.g., `LangChain SemanticCache`) to handle human phrasing variations and drastically reduce API latency.
* **Advanced RAG Structure:** Implementing `MarkdownHeaderTextSplitter` and Parent Document Retrieval (small-to-big chunking) to solve the "Chunk Boundary Problem" and ensure long stack traces aren't split during ingestion.
* **Conversational Memory:** Expanding the LangGraph `GraphState` to ingest the Streamlit `st.session_state` chat history, giving the Copilot true multi-turn contextual awareness for prolonged debugging sessions.

## Live Demo
https://ai-enterprise-rag-imdmo4ccx2bs8igsyxv6p9.streamlit.app/