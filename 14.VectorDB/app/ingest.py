from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma

from app.embeddings import embeddings

loader = PyPDFLoader("data/deloitte_overview_summary.pdf")
documents = loader.load()

splitter = RecursiveCharacterTextSplitter(
    chunk_size = 500,
    chunk_overlap =100
)
chunks = splitter.split_documents(documents)

for chunk in chunks:
    chunk.metadata["category"] = "backend"
    chunk.metadata["document_type"] = "technical_notes"

vector_store = Chroma.from_documents(
    documents = chunks,
    embedding = embeddings,
    collection_name = "deloitte_overview",
    persist_directory="./chroma_db"
)

print(f"Successfully stored {len(chunks)} chunks")