from crewai.tools import tool
from chromadb import PersistentClient
from chromadb.utils import embedding_functions
from pathlib import Path

# Initialize Chroma once
def _init_chroma():
    client = PersistentClient(path="./chroma_db")
    emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    collection = client.get_or_create_collection(name="finance_tips", embedding_function=emb_fn)
    
    # Load knowledge only once
    if collection.count() == 0:
        # Get correct path to knowledge file
        knowledge_path = Path(__file__).parent.parent.parent / "knowledge" / "finance_tips.md"
        
        if knowledge_path.exists():
            with open(knowledge_path, "r", encoding="utf-8") as f:
                lines = [line.strip() for line in f.read().split("\n") 
                        if line.strip() and not line.startswith("#")]
            collection.add(documents=lines, ids=[f"id_{i}" for i in range(len(lines))])
    return collection

chroma_collection = _init_chroma()

@tool
def finance_rag_tool(query: str) -> str:
    """Retrieve personal finance best practices."""
    results = chroma_collection.query(query_texts=[query], n_results=2)
    return "\n".join(results["documents"][0])