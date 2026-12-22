from langchain_chroma import Chroma
from app.embeddings import embeddings

vector_store = Chroma(
    collection_name="deloitte_overview",
    embedding_function=embeddings,
    persist_directory="./chroma_db"
)

def retrieve_documents(question: str, k: int = 3):
    results = vector_store.similarity_search(
        query=question,
        k=k,
        filter={"category": "backend"}
    )
    return results
