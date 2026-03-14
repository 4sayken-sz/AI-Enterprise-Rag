import os
import pickle
from dotenv import load_dotenv
from langchain_core.globals import set_llm_cache
from langchain_community.cache import SQLiteCache
from langchain_openai import ChatOpenAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.retrievers import BM25Retriever

load_dotenv()
core_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(core_dir, ".langchain.db")

# CACHE & LLM SETUP
set_llm_cache(SQLiteCache(database_path=db_path))

llm = ChatOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    model="google/gemma-3-12b-it:free"
)


# HYBRID RETRIEVER CONFIGURATION
class CustomEnsembleRetriever:
    def __init__(self, retrievers, weights):
        self.retrievers = retrievers
        self.weights = weights

    def invoke(self, query):
        doc_lists = [retriever.invoke(query) for retriever in self.retrievers]
    
        rrf_score = {}
        doc_map = {}
        k = 60 # Standard RRF constant
        
        for doc_list, weight in zip(doc_lists, self.weights):
            for rank, doc in enumerate(doc_list):
                doc_id = doc.page_content 
                if doc_id not in rrf_score:
                    rrf_score[doc_id] = 0
                    doc_map[doc_id] = doc
                rrf_score[doc_id] += weight * (1 / (rank + k))
        
        sorted_docs = sorted(rrf_score.items(), key=lambda x: x[1], reverse=True)
        return [doc_map[doc_id] for doc_id, score in sorted_docs]


def get_ensemble_retriever():
    chroma_dir = os.path.join(core_dir, "chroma_db")
    docs_path = os.path.join(core_dir, "all_docs.pkl")

    #  Load Vector DB (Semantic)
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Chroma(
        persist_directory=chroma_dir,
        embedding_function=embeddings
    )
    chroma_retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    # Load Keyword DB (Exact Match / BM25)
    with open(docs_path, "rb") as f:
        all_docs = pickle.load(f)
        
    bm25_retriever = BM25Retriever.from_documents(all_docs)
    bm25_retriever.k = 3

    # Fuse Retrievers
    ensemble_retriever = CustomEnsembleRetriever(
        retrievers=[chroma_retriever, bm25_retriever],
        weights=[0.5, 0.5]
    )
    
    return ensemble_retriever


if __name__ == "__main__":
    print("Initializing Hybrid Retriever...")
    retriever = get_ensemble_retriever()
    
    query = "KeyError: 'headers' in PayloadAnalyzer"
    print(f"\nRunning test query: '{query}'\n")
    
    results = retriever.invoke(query)
    
    print("--- Top 2 Results ---")
    for i, doc in enumerate(results[:2]):
        print(f"\nResult {i+1}:")
        print(f"Metadata: {doc.metadata}")
        print(f"Content Snippet: {doc.page_content[:250]}...\n{'-'*40}")