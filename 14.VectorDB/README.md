# Week 5 -- RAG: Chat with Your Documents

A beginner-friendly Retrieval-Augmented Generation (RAG) project using
**Python, LangChain, ChromaDB, Hugging Face embeddings, and Ollama**.

This project loads documents, splits them into chunks, creates
embeddings, stores them in ChromaDB, retrieves relevant content for a
question, and uses an LLM to generate an answer grounded in the
retrieved content.

## 1. Learning Objectives

-   Load PDF documents using LangChain document loaders.
-   Split long documents into smaller, overlapping chunks.
-   Generate embeddings using a Hugging Face model.
-   Store and persist embeddings in ChromaDB.
-   Retrieve relevant chunks using semantic similarity.
-   Add metadata and filter search results.
-   Build a RAG pipeline that answers questions using retrieved context.
-   Return source information with answers.

## 2. How RAG Works

RAG has two main stages.

### Stage A: Document Ingestion

1.  Load a PDF or another supported document.
2.  Split it into smaller chunks.
3.  Generate an embedding for each chunk.
4.  Store the chunks, embeddings, and metadata in ChromaDB.

``` text
PDF documents
     |
     v
Document Loader
     |
     v
Text Splitter
     |
     v
Embedding Model
     |
     v
ChromaDB Vector Store
```

### Stage B: Question Answering

1.  Receive a user's question.
2.  Convert the question into an embedding.
3.  Search ChromaDB for relevant chunks.
4.  Pass the retrieved chunks and question to the LLM.
5.  Generate an answer based on the supplied context.

``` text
User Question
     |
     v
Question Embedding
     |
     v
ChromaDB Similarity Search
     |
     v
Relevant Document Chunks
     |
     v
Prompt + LLM
     |
     v
Answer with Sources
```

The vector database retrieves relevant information; the LLM uses that
information to formulate the answer.

## 3. Technologies

  Technology                           Purpose
  ------------------------------------ -------------------------------------------------------
  Python                               Main programming language
  LangChain                            Connects loading, splitting, retrieval, and LLM steps
  ChromaDB                             Stores and searches document embeddings
  Hugging Face Sentence Transformers   Creates text embeddings
  `all-MiniLM-L6-v2`                   Embedding model used in this project
  OpenAI API                           Generates natural-language answers
  PyPDF                                Reads PDF documents
  python-dotenv                        Loads environment variables from `.env`

## 4. Project Structure

``` text
RAG_WEEK5/
├── data/
│   └── fastapi_notes.pdf
├── app/
│   ├── __init__.py
│   ├── embeddings.py
│   ├── ingest.py
│   ├── retrieve.py
│   └── generate.py
├── chroma_db/
│   └── (created automatically)
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

### File Responsibilities

-   `data/`: Documents to search.
-   `app/embeddings.py`: Configures the embedding model.
-   `app/ingest.py`: Loads documents, splits them, adds metadata, and
    stores them in ChromaDB.
-   `app/retrieve.py`: Connects to the persisted vector store and
    retrieves relevant chunks.
-   `app/generate.py`: Sends retrieved context and the question to the
    LLM.
-   `chroma_db/`: Local persisted ChromaDB data.

## 5. Setup

### Prerequisites

-   Python 3.10 or later, using a version supported by the installed
    packages.
-   Ollama installed and running locally.
-   A model downloaded through Ollama (this README uses `gemma3:1b`).
-   A PDF or other supported document to use as source material.

### Step 1: Create the Project

``` bash
mkdir RAG_WEEK5
cd RAG_WEEK5
mkdir data app
touch app/__init__.py
```

### Step 2: Create and Activate a Virtual Environment

macOS/Linux:

``` bash
python3 -m venv venv
source venv/bin/activate
```

Windows PowerShell:

``` powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

Create `requirements.txt`:

``` text
langchain
langchain-community
langchain-chroma
langchain-huggingface
langchain-text-splitters
langchain-ollama
chromadb
sentence-transformers
pypdf
python-dotenv
```

Install:

``` bash
pip install -r requirements.txt
```

### Step 4: Install and Prepare Ollama

Install Ollama for your operating system from:

https://ollama.com/

Pull the model used in this example:

```bash
ollama pull gemma3:1b
```

Test that it responds:

```bash
ollama run gemma3:1b
```

Keep Ollama running locally when you execute the application. Its default
local API address is `http://localhost:11434`.

Install the LangChain integration if you have not installed the project
requirements yet:

```bash
pip install langchain-ollama
```

You do not need an OpenAI API key for this Ollama-based setup.

### Step 5: Add a Document

Put a PDF in the `data/` directory, for example:

``` text
data/fastapi_notes.pdf
```

Use documents you have permission to process.

## 6. Implementation

### 6.1 Create the Embedding Model

In `app/embeddings.py`:

``` python
from langchain_huggingface import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
```

An embedding model converts text into a numerical vector. Texts with
related meanings are generally represented by vectors that are closer in
the embedding space.

### 6.2 Load, Split, and Store Documents

In `app/ingest.py`:

``` python
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma

from app.embeddings import embeddings

# 1. Load the PDF
loader = PyPDFLoader("data/fastapi_notes.pdf")
documents = loader.load()

# 2. Split into smaller chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)
chunks = splitter.split_documents(documents)

# 3. Add metadata to each chunk
for chunk in chunks:
    chunk.metadata["category"] = "backend"
    chunk.metadata["document_type"] = "technical_notes"

# 4. Store chunks and embeddings in ChromaDB
vector_store = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    collection_name="fastapi_knowledge",
    persist_directory="./chroma_db"
)

print(f"Successfully stored {len(chunks)} chunks.")
```

**Understanding chunking:**

-   `chunk_size=500` sets the approximate maximum chunk length in
    characters for this splitter.
-   `chunk_overlap=100` repeats some text between neighboring chunks.
-   Overlap helps preserve context when a relevant passage falls near a
    chunk boundary.

The PDF loader also provides metadata such as source filename and page
number. The custom metadata fields make filtering possible later.

### 6.3 Retrieve Relevant Chunks

In `app/retrieve.py`:

``` python
from langchain_chroma import Chroma

from app.embeddings import embeddings

vector_store = Chroma(
    collection_name="fastapi_knowledge",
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
```

-   `question` is the user's query.
-   `k=3` asks ChromaDB for the three most relevant chunks.
-   `filter` restricts results to chunks with `category` set to
    `backend`.

The filter works only when the indexed chunks contain the matching
metadata field and value.

### 6.4 Generate an Answer Using Ollama

In `app/generate.py`:

``` python
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

from app.retrieve import retrieve_documents

llm = ChatOllama(
    model="gemma3:1b",
    temperature=0
)

prompt = ChatPromptTemplate.from_template("""
You are a helpful technical assistant.

Answer the question using only the context below.
If the answer is not available in the context, say that
you do not have enough information.

Context:
{context}

Question:
{question}
""")


def ask_question(question: str):
    # 1. Retrieve relevant chunks
    documents = retrieve_documents(question, k=3)

    if not documents:
        return {
            "answer": "I could not find relevant information in the documents.",
            "sources": []
        }

    # 2. Combine retrieved text into context
    context = "\n\n".join(
        document.page_content for document in documents
    )

    # 3. Create the prompt and call the LLM
    messages = prompt.format_messages(
        context=context,
        question=question
    )
    response = llm.invoke(messages)

    # 4. Return the answer and source metadata
    sources = [
        {
            "source": document.metadata.get("source"),
            "page": document.metadata.get("page")
        }
        for document in documents
    ]

    return {
        "answer": response.content,
        "sources": sources
    }


if __name__ == "__main__":
    question = input("Ask a question about your documents: ")
    result = ask_question(question)

    print("\nAnswer:")
    print(result["answer"])

    print("\nSources:")
    for source in result["sources"]:
        print(source)
```

The model name must match a model you have pulled with Ollama. You can
choose another locally available model and update the `model` value.

## 7. Run the Project

Run ingestion first:

``` bash
python -m app.ingest
```

Then ask a question:

``` bash
python -m app.generate
```

Example interaction (illustrative; actual output depends on your PDF):

``` text
Ask a question about your documents: What is FastAPI?

Answer:
FastAPI is a Python framework used to build APIs.

Sources:
{'source': 'data/fastapi_notes.pdf', 'page': 0}
```

## 8. Important Concepts

### Embeddings

Embeddings represent text as numerical vectors. They help find content
based on meaning, rather than relying only on exact keyword matches.

### Vector Database

A vector database stores embeddings and supports similarity searches.
ChromaDB stores document chunks and retrieves semantically relevant
content in this project.

### Embedding Model vs. LLM

These are two different model responsibilities:

- **Hugging Face `all-MiniLM-L6-v2`** converts document chunks and user
  questions into vectors for semantic search.
- **Ollama `gemma3:1b`** receives the retrieved text and question, then
  generates the natural-language answer.

Ollama is the LLM in this project; it does not replace ChromaDB.
Using Ollama for answer generation does not automatically change the
embedding model.

### Similarity Search

Similarity search compares the question embedding with stored document
embeddings and returns the closest matches.

### Chunking

Chunking divides large documents into smaller pieces. This makes
retrieval more focused and helps keep the context sent to the LLM
manageable.

### Metadata

Metadata is additional information stored alongside a chunk, for
example:

``` python
{
    "source": "data/fastapi_notes.pdf",
    "page": 2,
    "category": "backend",
    "document_type": "technical_notes"
}
```

Metadata can narrow searches to particular document types, categories,
sources, or pages.

### Retrieval-Augmented Generation

RAG combines retrieval with text generation. The application first
retrieves relevant information from your documents and supplies it to
the LLM as context.

## 9. Testing Checklist

-   [ ] Ask a question whose answer is clearly present in the PDF.
-   [ ] Ask a question whose answer is not present in the PDF.
-   [ ] Ask an unrelated question.
-   [ ] Ask the same question in different words.
-   [ ] Check whether the returned source and page are correct.
-   [ ] Test retrieval with and without the metadata filter.
-   [ ] Add a second PDF and test retrieval across both documents.
-   [ ] Check whether the answer is supported by the retrieved context.

## 10. Common Issues

### Ollama connection error

-   Make sure Ollama is installed and running.
-   Check that the model has been downloaded with `ollama pull gemma3:1b`.
-   Check that the model name in `ChatOllama` matches the downloaded model.
-   Ollama's default local API address is `http://localhost:11434`.
-   Try `ollama run gemma3:1b` in a terminal to verify the model works.

### PDF file not found

Check that the file exists at the path supplied to `PyPDFLoader` and
that the filename and extension match.

### No relevant documents returned

-   Run ingestion before retrieval.
-   Confirm that the collection name and persistence directory match in
    both scripts.
-   Check that the metadata filter matches the metadata stored during
    ingestion.
-   Try a broader question or temporarily remove the filter.

### Duplicate chunks after re-running ingestion

Running `Chroma.from_documents()` repeatedly can add duplicate records
to an existing collection. During early experiments, you can delete the
local `chroma_db/` directory and run ingestion again. Do this only if
you are comfortable deleting the indexed data. A more robust workflow
uses stable document IDs and updates or upserts records.

### Embedding model download

The Hugging Face model may download the first time it runs. Allow time
for the download and ensure your environment can access the model.

## 11. Git Ignore

Add this to `.gitignore`:

``` gitignore
venv/
.env
__pycache__/
*.pyc
chroma_db/
```

Do not commit API keys or private document contents. The vector database
can usually be regenerated from the source documents.

## 12. Suggested Improvements

1.  Support multiple PDFs automatically.
2.  Return source filenames and page numbers in a cleaner format.
3.  Experiment with chunk sizes and overlap values.
4.  Compare different embedding models.
5.  Add a FastAPI endpoint for question answering.
6.  Add conversation history for follow-up questions.
7.  Add document-level metadata filters.
8.  Evaluate answer quality and whether retrieved chunks support the
    answer.

## Learning Goal

By the end of Week 5, you should be able to explain and build the
complete RAG flow:

**Load documents → Split into chunks → Generate embeddings → Store in
ChromaDB → Retrieve relevant chunks → Send context to an LLM → Generate
an answer.**

The goal is not just to use LangChain APIs, but to understand what each
stage does and how the pieces work together.

---

# Week 6 -- Better Retrieval and Full-Stack RAG

Week 6 extends the Week 5 project. Keep the existing document ingestion,
ChromaDB collection, Hugging Face embedding model, and Ollama answer-generation
setup. The new work improves retrieval and exposes the RAG pipeline through
FastAPI, then connects it to a React chat interface.

## 13. Week 6 Learning Objectives

By the end of this week, the project should:

- Search documents using both semantic similarity and keyword matching.
- Combine ranked results using Reciprocal Rank Fusion (RRF).
- Re-rank candidate chunks using a cross-encoder model.
- Expose question answering through a FastAPI endpoint.
- Return answers together with source filenames and page numbers.
- Provide a React chat interface that calls the FastAPI backend.

## 14. Updated Architecture

```text
                         React Chat UI
                              |
                         POST /chat
                              |
                         FastAPI API
                              |
                         RAG Service
                              |
                    Hybrid Retrieval Pipeline
                       /              \
              Semantic Search      Keyword Search
                (ChromaDB)             (BM25)
                       \              /
                       Result Fusion (RRF)
                              |
                          Re-ranking
                         (Cross-encoder)
                              |
                    Top relevant document chunks
                              |
                    Prompt + Ollama (Gemma 3)
                              |
                       Answer + Sources
                              |
                         React Chat UI
```

The embedding model and the answer-generation model still have separate jobs:

- `all-MiniLM-L6-v2` embeds document chunks and questions for semantic search.
- ChromaDB stores vectors, document text, and metadata.
- BM25 finds chunks with matching words and terms.
- The cross-encoder scores a question and candidate chunk together.
- Ollama `gemma3:1b` generates the final response from the selected context.

## 15. Updated Project Structure

This is an incremental extension of the Week 5 project. You do not need to
create a second virtual environment or re-ingest documents unless you change
the ingestion logic or metadata.

```text
RAG_WEEK5/
├── data/
│   └── fastapi_concepts.pdf
├── app/
│   ├── __init__.py
│   ├── embeddings.py
│   ├── ingest.py
│   ├── retrieve.py              # Week 5 semantic-search baseline
│   ├── generate.py              # Week 5 CLI baseline
│   ├── hybrid_search.py         # Week 6: BM25 + semantic search + RRF
│   ├── reranker.py              # Week 6: cross-encoder re-ranking
│   ├── main.py                  # Week 6: FastAPI application
│   ├── routers/
│   │   ├── __init__.py
│   │   └── chat.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── chat.py
│   └── services/
│       ├── __init__.py
│       └── rag_service.py
├── frontend/
│   └── React application
├── chroma_db/
│   └── (created automatically)
├── venv/
├── .gitignore
├── requirements.txt
└── README.md
```

### New file responsibilities

- `app/hybrid_search.py`: performs BM25 keyword search, semantic search,
  and combines their rankings.
- `app/reranker.py`: scores retrieved question/chunk pairs and returns the
  strongest matches.
- `app/schemas/chat.py`: defines validated API request and response shapes.
- `app/services/rag_service.py`: coordinates retrieval, re-ranking, and
  answer generation.
- `app/routers/chat.py`: defines the `/chat` endpoint.
- `app/main.py`: creates the FastAPI app and registers routers and CORS.
- `frontend/`: contains the React chat interface.

## 16. Install Week 6 Dependencies

Keep the Week 5 dependencies. Add the packages needed for keyword search
and the API:

```bash
pip install rank-bm25 fastapi uvicorn
```

The cross-encoder package is provided by `sentence-transformers`, which is
already in the Week 5 requirements. Add the following lines to
`requirements.txt` if they are not already present:

```text
rank-bm25
fastapi
uvicorn[standard]
```

You can regenerate the complete environment file after installing with:

```bash
pip freeze > requirements.txt
```

For a reproducible project, review the generated versions before committing.

## 17. Hybrid Search: Keyword + Semantic Search

### 17.1 Why use hybrid search?

Semantic search compares the meaning of a question and document chunks using
embeddings. It is useful when the question uses different wording from the
source document.

Keyword search looks for matching terms. It can be especially useful for exact
technical names, error messages, function names, configuration keys, and IDs.

Example: a question containing `check_same_thread` may benefit from keyword
matching, while a question such as "How can I safely share a SQLite connection
across threads?" may benefit from semantic search.

| Search type | Strength | Example |
|---|---|---|
| Semantic | Finds related meaning | "How are dependencies supplied to routes?" |
| Keyword (BM25) | Finds matching terms | `Depends`, `check_same_thread` |
| Hybrid | Combines both | Natural-language questions containing exact terms |

### 17.2 BM25 keyword search

BM25 is a ranking method that scores documents based on query-term matches.
It considers term frequency, how common a term is across the collection, and
document length. It does not require embeddings.

A small standalone example:

```python
from rank_bm25 import BM25Okapi

texts = [
    "FastAPI uses Depends for dependency injection.",
    "SQLAlchemy manages database sessions.",
    "React calls backend APIs using HTTP requests."
]

# A simple tokenizer for a learning example.
tokenized_texts = [text.lower().split() for text in texts]
bm25 = BM25Okapi(tokenized_texts)

query = "FastAPI Depends dependency injection"
scores = bm25.get_scores(query.lower().split())

ranked = sorted(
    zip(scores, texts),
    key=lambda item: item[0],
    reverse=True
)

for score, text in ranked:
    print(round(float(score), 3), text)
```

This simple tokenizer is sufficient to understand the idea. A production
search pipeline should use a more thoughtful tokenizer, including suitable
handling for punctuation, code identifiers, and technical terms.

### 17.3 Semantic search

The Week 5 `retrieve.py` already performs semantic search with ChromaDB:

```python
results = vector_store.similarity_search(
    query=question,
    k=5
)
```

Keep this as the semantic-search baseline. Use the same embedding model and
ChromaDB collection that were used during ingestion.

### 17.4 Combine rankings with Reciprocal Rank Fusion

BM25 scores and vector-store similarity scores are not necessarily on the
same scale. Instead of directly adding those raw scores, Reciprocal Rank
Fusion (RRF) combines the rank positions from multiple result lists.

A common RRF formula is:

```text
RRF_score(document) = sum( 1 / (k + rank) )
```

Here, `rank` is the document's position in one result list (starting at 1),
and `k` is a smoothing constant, often set to 60. A document appearing near
the top of both lists receives a stronger combined score.

Example helper:

```python
def reciprocal_rank_fusion(result_lists, k=60):
    fused_scores = {}
    documents = {}

    for results in result_lists:
        for rank, document in enumerate(results, start=1):
            # Use source, page, and text as a simple stable identity for
            # this learning project. A production system should use a
            # persistent unique chunk ID.
            key = (
                document.metadata.get("source"),
                document.metadata.get("page"),
                document.page_content
            )
            documents[key] = document
            fused_scores[key] = fused_scores.get(key, 0.0) + 1 / (k + rank)

    ranked_keys = sorted(
        fused_scores,
        key=fused_scores.get,
        reverse=True
    )
    return [documents[key] for key in ranked_keys]
```

The RRF helper expects each search method to return a list of LangChain
`Document` objects ordered from most relevant to least relevant. Your next
implementation task is to create the BM25 and ChromaDB result lists and pass
both lists to this helper.

Important: this example uses a simple composite identity. If two separate
chunks have identical source, page, and text, they will be treated as one
result. For a larger application, assign and preserve a unique ID for every
chunk during ingestion.

## 18. Re-ranking with a Cross-Encoder

Hybrid search produces a candidate list. Re-ranking performs a second,
more focused relevance check on those candidates.

A bi-encoder embedding model represents the query and document separately,
which makes vector search efficient. A cross-encoder reads the query and a
candidate document together and predicts how relevant that pair is. It is
usually more expensive per candidate, so it is commonly applied to a smaller
set of retrieved chunks.

Suggested learning model:

```text
cross-encoder/ms-marco-MiniLM-L-6-v2
```

Example implementation in `app/reranker.py`:

```python
from sentence_transformers import CrossEncoder

reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def rerank_documents(question: str, documents: list, top_n: int = 3):
    if not documents:
        return []

    pairs = [
        (question, document.page_content)
        for document in documents
    ]
    scores = reranker.predict(pairs)

    ranked = sorted(
        zip(scores, documents),
        key=lambda item: float(item[0]),
        reverse=True
    )
    return [document for _, document in ranked[:top_n]]
```

The scores are relevance scores for ordering candidates; do not interpret them
as calibrated probabilities. Re-ranking cannot recover a chunk that the first
retrieval stage did not find, so the candidate search still matters.

## 19. Expose the RAG Pipeline with FastAPI

The API separates the frontend from the RAG implementation. React sends a
question to FastAPI; FastAPI calls the RAG service and returns an answer plus
source metadata.

### 19.1 Request and response schemas

Create `app/schemas/chat.py`:

```python
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class SourceItem(BaseModel):
    source: str | None = None
    page: int | None = None


class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceItem]
```

### 19.2 RAG service

Create `app/services/rag_service.py`. Move the orchestration logic from
`generate.py` into a reusable function. The following is the intended flow;
connect `hybrid_search` and `reranker` to the functions you implement in the
previous sections:

```python
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

# Import your own functions after implementing them.
# from app.hybrid_search import hybrid_retrieve
# from app.reranker import rerank_documents

llm = ChatOllama(model="gemma3:1b", temperature=0)

prompt = ChatPromptTemplate.from_template("""
Answer the question using only the context below.
If the answer is not available in the context, say you do not have enough
information in the indexed documents.

Context:
{context}

Question:
{question}
""")


def answer_question(question: str):
    # Replace this line with your completed hybrid retrieval function.
    # candidates = hybrid_retrieve(question, k=10)
    # documents = rerank_documents(question, candidates, top_n=3)
    raise NotImplementedError(
        "Connect hybrid retrieval and re-ranking before enabling the API."
    )

    # Once retrieval is connected:
    # context = "\n\n".join(doc.page_content for doc in documents)
    # response = llm.invoke(
    #     prompt.format_messages(context=context, question=question)
    # )
    # sources = [
    #     {
    #         "source": doc.metadata.get("source"),
    #         "page": doc.metadata.get("page")
    #     }
    #     for doc in documents
    # ]
    # return {"answer": response.content, "sources": sources}
```

This is deliberately a service skeleton, not a complete runnable endpoint:
finish and test retrieval first, then remove the `NotImplementedError` and
uncomment/adapt the generation and source-return code.

### 19.3 Chat router

Create `app/routers/chat.py`:

```python
from fastapi import APIRouter, HTTPException
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.rag_service import answer_question

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        result = answer_question(request.question)
        return ChatResponse(
            question=request.question,
            answer=result["answer"],
            sources=result["sources"]
        )
    except Exception as exc:
        # Log the detailed exception on the server in a real application.
        raise HTTPException(
            status_code=500,
            detail="The RAG request could not be completed."
        ) from exc
```

A normal `def` endpoint is used here because the LangChain calls shown above
are synchronous. FastAPI runs synchronous path operations in a thread pool.
If you later switch to asynchronous model/database clients, revisit the
endpoint and service design rather than mixing blocking calls into `async def`.

### 19.4 FastAPI application and CORS

Create `app/main.py`:

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers.chat import router as chat_router

app = FastAPI(title="Document RAG API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

app.include_router(chat_router)


@app.get("/health")
def health():
    return {"status": "ok"}
```

If your React development server uses a different origin, update
`allow_origins` to match it. Avoid allowing every origin in production.

Run the API from the project root, with the virtual environment activated:

```bash
uvicorn app.main:app --reload
```

Open the interactive API documentation at:

```text
http://127.0.0.1:8000/docs
```

The chat endpoint is:

```text
POST http://127.0.0.1:8000/chat
```

Example request:

```json
{
  "question": "How does dependency injection work in FastAPI?"
}
```

Example response shape (the actual answer and sources depend on the indexed
PDF and completed retrieval implementation):

```json
{
  "question": "How does dependency injection work in FastAPI?",
  "answer": "FastAPI uses Depends to provide reusable dependencies...",
  "sources": [
    {
      "source": "data/fastapi_concepts.pdf",
      "page": 8
    }
  ]
}
```

## 20. Build the React Chat Interface

Create a React application inside `frontend/`. For example, using Vite:

```bash
npm create vite@latest frontend -- --template react
cd frontend
npm install
npm run dev
```

The Vite development server commonly runs at `http://localhost:5173`.

A minimal request function in React:

```javascript
export async function sendQuestion(question) {
  const response = await fetch("http://127.0.0.1:8000/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question })
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || "Unable to get an answer.");
  }

  return response.json();
}
```

The chat component should maintain:

- A list of messages with a role (`user` or `assistant`).
- The current input value.
- A loading state while the API is responding.
- An error message if the request fails.
- The source list returned with the assistant answer.

A simple interaction sequence:

1. The user enters a question and presses Send.
2. React displays the user's message and sets loading to true.
3. React calls `POST /chat`.
4. FastAPI runs hybrid retrieval, re-ranking, and Ollama generation.
5. React displays the answer and its source filenames/page numbers.
6. React sets loading to false and allows the next question.

For the first version, use ordinary request/response HTTP. Streaming responses
can be a later improvement; they are not required to complete Week 6.

## 21. End-to-End Testing Checklist

### Retrieval quality

- [ ] Test a question containing an exact code identifier such as `Depends`.
- [ ] Test a paraphrased question that does not repeat the document wording.
- [ ] Compare BM25-only, semantic-only, and hybrid results.
- [ ] Check whether RRF moves useful results higher in the ranking.
- [ ] Compare the candidate order before and after re-ranking.
- [ ] Ask a question whose answer is absent from the documents.

### FastAPI

- [ ] Check `GET /health`.
- [ ] Check `POST /chat` with a valid question.
- [ ] Check an empty question and an overly long question.
- [ ] Check behavior when no relevant chunks are found.
- [ ] Check that source filenames and page numbers are returned.
- [ ] Open `/docs` and test the endpoint from Swagger UI.

### React

- [ ] Send a question from the chat interface.
- [ ] Display both user and assistant messages.
- [ ] Show a loading indicator while waiting.
- [ ] Display API errors clearly.
- [ ] Display source references under the answer.
- [ ] Test multiple messages in one browser session.

## 22. Common Design Notes

### Retrieval count and re-ranking

Retrieve a larger candidate set first (for example, 10 to 20 chunks), then
re-rank it and pass a smaller set (for example, 3 to 5 chunks) to the LLM.
These are starting points, not universal optimal values. Measure retrieval
quality on your own questions and documents.

### Source page numbering

PDF loaders may store page numbers as zero-based values. If you display page
numbers to people, check the loader's metadata convention and decide whether
to add one for a human-readable page number. Keep the raw metadata consistent
internally.

### Re-indexing documents

If you change the source PDF, chunking settings, embedding model, or metadata,
rebuild the vector index so the stored chunks match the new configuration.
Avoid repeatedly inserting the same chunks into a persistent ChromaDB
collection without stable IDs or an explicit collection reset strategy.

### Conversation history

The first chat version can answer each question independently. A later
improvement can send recent conversation history to the backend, while still
retrieving document context for each new question. Do not assume that a
stateless `/chat` endpoint automatically remembers earlier messages.

### Security and configuration

- Keep local model services and development APIs bound to trusted interfaces.
- Do not expose private documents or the ChromaDB directory publicly.
- Restrict CORS to the frontend origins you trust.
- Validate request sizes and handle model/database errors.
- Do not return internal stack traces to the browser.

## 23. Week 6 Completion Goal

The finished application should support this flow:

**React question → FastAPI → BM25 + ChromaDB semantic search → RRF →
Cross-encoder re-ranking → Ollama answer generation → answer and sources
returned to React.**

At the end of Week 6, you should be able to explain not only how to build a
RAG pipeline, but also how to improve retrieval quality and integrate it into
a full-stack application.

## 24. Future Improvements (After Week 6)

1. Add conversation history and follow-up questions.
2. Add document upload and re-indexing endpoints.
3. Add streaming responses for a more responsive chat experience.
4. Add authentication and per-user document access.
5. Evaluate retrieval with a fixed set of questions and expected source chunks.
6. Add tests for retrieval, API schemas, and React components.

---

**Project status:** Week 5 documents and semantic RAG pipeline are the
baseline. Week 6 sections describe the next implementation steps. Sections
marked as skeletons or examples must be connected and tested in your local
project before treating the full-stack application as complete.
