import re
from collections import defaultdict
from pathlib import Path
from uuid import uuid4

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.models.document import DocumentChunk

CHAT_MODEL = "gemma3:1b"
EMBEDDING_MODEL = "nomic-embed-text"
OLLAMA_BASE_URL = "http://localhost:11434"
CHROMA_DIR = Path(__file__).resolve().parents[2]/"data"/"chroma"
COLLECTION_NAME = "study_notes"
_vector_store = None

def get_vector_store():
    global _vector_store 
    if _vector_store is None:
        embeddings = OllamaEmbeddings(
            model = EMBEDDING_MODEL,
            base_url = OLLAMA_BASE_URL
        )
        _vector_store = Chroma(
            collection_name = COLLECTION_NAME,
            embedding_function = embeddings,
            persist_directory = str(CHROMA_DIR)
        )
    return _vector_store

def index_text(filename:str, text:str) -> int:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size = 700,
        chunk_overlap = 100,
    )

    pieces = splitter.split_text(text)
    chunks = [
        DocumentChunk(text=piece, source=filename, chunk_index = index)
        for index, piece in enumerate(pieces)
    ]
    documents = [
        Document(
            page_content = chunk.text,
            metadata = {"source" : chunk.source, "chunk_index":chunk.chunk_index},
        )
        for chunk in chunks
    ]

    get_vector_store().add_documents(
        documents,
        ids = [str(uuid4()) for _ in documents],
    )
    return len(chunks)


def list_documents() -> list[dict[str, str |int]]:
    stored = get_vector_store().get(include=["metadatas"])
    counts: dict[str, int] = {}
    for metadata in stored["metadatas"]:
        filename = metadata.get("source", "Unknown file")
        counts[filename] = counts.get(filename, 0)+1
    return [
        {"filename": filename, "chunks": count}
        for filename, count in sorted(counts.items())
    ]

def tokenize(text:str) -> set[str]:
    return set(re.findall(r"\w+", text.lower()))

def documents_key(document: Document) -> tuple[str, str, str]:
    return(
        document.metadata.get("source",""),
        str(document.metadata.get("chunk_index", "")),
        document.page_content,
    )

def hybrid_search(question: str, top_k: int = 4) -> list[Document]:
    store = get_vector_store()
    # Find meaning-based matches from Chroma.
    semantic_results = store.similarity_search(question, k=8)
    # Read stored text so the simple keyword search can rank it too.
    stored = store.get(include=["documents", "metadatas"])
    question_words = tokenize(question)
    keyword_matches = []

    for text, metadata in zip(stored["documents"], stored["metadatas"]):
        matching_words = len(question_words & tokenize(text))
        if matching_words:
            keyword_matches.append(
                (matching_words, Document(page_content=text, metadata=metadata))
            )

    keyword_matches.sort(
        key=lambda item: (-item[0], documents_key(item[1]))
    )
    ranked_lists = [
        semantic_results,
        [document for _, document in keyword_matches[:8]],
    ]

    # Reciprocal rank fusion combines rank positions, not raw search scores.
    scores: defaultdict[tuple[str, str, str], float] = defaultdict(float)
    documents_by_key = {}
    for results in ranked_lists:
        for rank, document in enumerate(results, start=1):
            key = documents_key(document)
            documents_by_key[key] = document
            scores[key] += 1 / (60 + rank)

    ordered_keys = sorted(
        documents_by_key,
        key=lambda key: (-scores[key], key),
    )
    return [documents_by_key[key] for key in ordered_keys[:top_k]]



def answer_question(question: str) -> tuple[str, list[str]]:
    store = get_vector_store()
    # Ask for a document before trying to answer a question.
    if not store.get()["ids"]:
        raise ValueError("Upload a .txt or .md document before asking a question.")

    matches = hybrid_search(question)
    if not matches:
        return "I couldn't find relevant information in your documents.", []

    context = []
    sources = []
    # Label each retrieved excerpt so the model can cite it.
    for index, document in enumerate(matches, start=1):
        source = document.metadata.get("source", "Unknown file")
        sources.append(source)
        context.append(f"[{index}] Source: {source}\n{document.page_content}")

    # Instruct the local chat model to answer only from retrieved notes.
    prompt = (
        "Answer using only the document excerpts below. If they do not "
        "contain the answer, say so. Keep the answer concise and cite "
        "relevant excerpts using [1], [2], etc.\n\n"
        f"Document excerpts:\n{chr(10).join(context)}\n\n"
        f"Question: {question}"
    )
    # Generate the answer locally with Ollama.
    response = ChatOllama(
        model=CHAT_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=0,
    ).invoke(prompt)

    return str(response.content), list(dict.fromkeys(sources))