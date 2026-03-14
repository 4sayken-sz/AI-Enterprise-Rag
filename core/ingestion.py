import os
import pickle
from langchain_community.document_loaders.generic import GenericLoader
from langchain_community.document_loaders.parsers import LanguageParser
from langchain_text_splitters import Language, RecursiveCharacterTextSplitter
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from rank_bm25 import BM25Okapi

def ingest_codebase(source_dir):
    print(f"Ingesting codebase from {source_dir}...")
    loader = GenericLoader.from_filesystem(
        source_dir,
        glob="**/*",
        suffixes=[".py"],
        parser=LanguageParser(language=Language.PYTHON, parser_threshold=50)
    )
    docs = loader.load()
    print(f" -> Loaded {len(docs)} code chunks via AST parsing.")
    return docs

def ingest_incidents(log_dir):
    print(f"Ingesting incident logs from {log_dir}...")
    loader = DirectoryLoader(log_dir, glob="**/*.md", loader_cls=TextLoader)
    raw_docs = loader.load()
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500, 
        chunk_overlap=50
    )
    docs = text_splitter.split_documents(raw_docs)
    print(f" -> Loaded {len(docs)} incident log chunks.")
    return docs

def main():
    core_dir = os.path.dirname(os.path.abspath(__file__))
    source_dir = os.path.join(core_dir, "target_system")
    log_dir = os.path.join(core_dir, "incident_logs")
    chroma_dir = os.path.join(core_dir, "chroma_db")
    bm25_path = os.path.join(core_dir, "bm25_index.pkl")
    docs_path = os.path.join(core_dir, "all_docs.pkl")

    code_docs = ingest_codebase(source_dir)
    incident_docs = ingest_incidents(log_dir)

    all_docs = code_docs + incident_docs
    print(f"\nTotal documents to index: {len(all_docs)}")

    # ChromaDB (Semantic/Vector Search)
    print("Building ChromaDB Vector Index...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Chroma.from_documents(
        documents=all_docs,
        embedding=embeddings,
        persist_directory=chroma_dir
    )
    print(f" -> Saved ChromaDB to {chroma_dir}")

    # BM25 (Keyword/Exact Match Search)
    print("Building BM25 Keyword Index...")
    
    tokenized_corpus = [doc.page_content.lower().split() for doc in all_docs]
    bm25 = BM25Okapi(tokenized_corpus)
    
    with open(bm25_path, "wb") as f:
        pickle.dump(bm25, f)
    print(f" -> Saved BM25 index to {bm25_path}")

    with open(docs_path, "wb") as f:
        pickle.dump(all_docs, f)
    print(f" -> Saved Document objects to {docs_path}")
    
    print("\nIngestion Complete!")

if __name__ == "__main__":
    main()