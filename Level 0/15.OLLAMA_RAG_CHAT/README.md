# Hands-on Project: Study Notes Q&A with Ollama

Build a small full-stack app that lets you upload study notes and ask questions about them. It uses React for the page, FastAPI for the API, Chroma for local vector storage, and Ollama for embeddings and answer generation.

This project is scoped to the concepts through week 6 of the MERN-to-GenAI roadmap. Build it one step at a time; don't add authentication, agents, cloud services, Docker, or unnecessary backend layers.

## Contents

- [Project overview](#project-overview)
- [Prerequisites and Ollama models](#prerequisites-and-ollama-models)
- [Step 1: Create the project folders](#step-1-create-the-project-folders)
- [Step 2: Create the virtual environment and install dependencies](#step-2-create-the-virtual-environment-and-install-dependencies)
- [Step 3: Create the backend files](#step-3-create-the-backend-files)
- [Step 4: Start and check the API](#step-4-start-and-check-the-api)
- [Step 5: Build the React page](#step-5-build-the-react-page)
- [Step 6: Try the full flow](#step-6-try-the-full-flow)
- [Common problems](#common-problems)
- [Keep the scope small](#keep-the-scope-small)

## Project overview

### What the app does

1. The user uploads a `.txt` or `.md` file.
2. FastAPI splits the text into overlapping chunks.
3. Ollama converts each chunk to an embedding; Chroma saves the chunks and vectors locally.
4. The user asks a question in the React page.
5. The backend retrieves relevant chunks using semantic and keyword search.
6. Ollama answers using those chunks and returns the source file name.

### Full-stack request flow

This diagram shows how browser requests travel through the backend to the local RAG components:

```text
React UI
  ├── POST /api/documents ── upload a notes file
  └── POST /api/chat ─────── ask a question
               │
               ▼
      FastAPI router
               │
               ▼
       schemas validate input/output
               │
               ▼
       RAG service (app/services/rag.py)
          ├── split text into chunks
          ├── Ollama embedding model ⇄ Chroma
          └── retrieved chunks → Ollama chat model
```

Use routers for HTTP endpoints, schemas for request/response validation, a small model for document chunks, and one service for the RAG flow. Keep the service functions direct and easy to follow. Skip repositories, elaborate dependency injection, and multiple service layers.

## Concepts you'll practice

| Roadmap | How this project uses it |
| --- | --- |
| Weeks 1–2: Python and FastAPI | Functions, modules, type hints, Pydantic request validation, and API routes |
| Week 3: LLM basics | Send retrieved context and a question to a local chat model |
| Week 4: RAG from scratch | Chunking, embeddings, similarity, and top-k retrieval |
| Week 5: Vector DB | Store and retrieve chunks in Chroma |
| Week 6: Better retrieval and React | Combine keyword and semantic results, rank them, and call the API from a React UI |

SQL and pandas are separate week-1 topics; don't add them to this app just to force them in. Chroma is the only persistence needed for this project's document search.

## Prerequisites and Ollama models

- Python 3.10+
- Node.js 20+ and npm
- [Ollama](https://ollama.com/)
- FastAPI and Uvicorn
- React with Vite
- LangChain's Ollama, Chroma, and text-splitter integrations

Install Python, Node.js, and Ollama if you don't already have them. Open a terminal and check that their commands are available:

Run these checks to confirm the required command-line tools are installed:

```bash
# Check that the runtimes and Ollama CLI are installed.
python3 --version
node --version
npm --version
ollama --version
```

Install Ollama from the linked site, then open the Ollama app. Ollama runs the models locally; this project does not send documents or questions to a hosted AI API.

Use one local model for generating answers and a separate embedding model:

Download the local chat and embedding models, then confirm they appear in Ollama:

```bash
# Download the local answer-generation and embedding models.
ollama pull gemma3:1b
ollama pull nomic-embed-text
# Confirm both models are installed.
ollama list
```

`gemma3:1b` is the chat model; `nomic-embed-text` is the embedding model. If you already have other Ollama models, choose compatible models and use those names in your app configuration. Ollama must be running while you use the app.

## Build from scratch

### Step 1: Create the project folders

From the repository root:

Run these commands from the repository root to create the app folders, enter the new project, and scaffold React:

```bash
# Run these commands from the repository root.
mkdir -p 15.OLLAMA_RAG_CHAT/app/models
mkdir -p 15.OLLAMA_RAG_CHAT/app/schemas
mkdir -p 15.OLLAMA_RAG_CHAT/app/routers
mkdir -p 15.OLLAMA_RAG_CHAT/app/services
mkdir -p 15.OLLAMA_RAG_CHAT/sample_docs
cd 15.OLLAMA_RAG_CHAT
# Create the React starter app with Vite.
npm create vite@latest frontend -- --template react
```

Use this small structure:

The completed project should have this folder and file layout:

```text
15.OLLAMA_RAG_CHAT/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── document.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── chat.py
│   │   └── document.py
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── chat.py
│   │   └── documents.py
│   └── services/
│       ├── __init__.py
│       └── rag.py
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── main.jsx
│   │   └── index.css
├── sample_docs/
│   └── python_notes.txt
├── .gitignore
├── requirements.txt
└── README.md
```

### Step 2: Create the virtual environment and install dependencies

In VS Code, create a new file named `requirements.txt` in the project root and paste in these package names:

These are the Python dependencies for the FastAPI and RAG backend:

```text
# Save these package names in the project-root requirements.txt file.
fastapi
uvicorn[standard]
python-multipart
langchain-chroma
langchain-ollama
langchain-text-splitters
```

What the packages are for:

- `fastapi`: define the HTTP API.
- `uvicorn[standard]`: run the FastAPI application locally.
- `python-multipart`: receive file uploads from the browser.
- `langchain-chroma`: connect LangChain documents to the Chroma vector database.
- `langchain-ollama`: create embeddings and chat responses using local Ollama models.
- `langchain-text-splitters`: split uploaded text into smaller, overlapping chunks.

Create and activate a virtual environment from the project root, then install the packages:

Run these commands from the project root to create an isolated Python environment and install the dependencies:

```bash
# Create an isolated environment for this project's Python packages.
python3 -m venv .venv
# Activate the environment in this terminal.
source .venv/bin/activate
# Upgrade pip, then install the packages listed in requirements.txt.
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

When the environment is active, your terminal prompt usually shows `(.venv)`. If you open a new terminal later, activate it again before running the API.

In VS Code Explorer, create these five empty files: `app/__init__.py`, `app/models/__init__.py`, `app/schemas/__init__.py`, `app/routers/__init__.py`, and `app/services/__init__.py`. They mark the folders as Python packages. Create the other backend files shown in the structure in your editor and copy in the matching code examples below.

The Vite command creates the `frontend/` files for you.

### Step 3: Create the backend files

Think of the request as moving through a few small steps:

The backend processes each request in this order:

```text
HTTP request → router → schema validation → RAG service → response schema → HTTP response
```

The router handles the web request. The service does the RAG work. Schemas describe the JSON going in and out. The model describes a document chunk used inside the app.

Create these files in dependency order: schemas and model first, then the RAG service, then routers, and `main.py` last. That way, each import points to a file you have already created.

#### `app/schemas/chat.py` — chat request and response shapes

Use Pydantic to check the question and describe what the endpoint returns. FastAPI reads the JSON body into `ChatRequest` and returns data shaped like `ChatResponse`.

Use these request and response models in `app/schemas/chat.py`:

```python
# Define validated input and output structures for the chat endpoint.
from pydantic import BaseModel, Field


# Validate the question sent by the frontend.
class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


# Describe the answer returned to the frontend.
class ChatResponse(BaseModel):
    answer: str
    sources: list[str]
```

For example, the request JSON is `{"question": "What is RAG?"}`. The response JSON is `{"answer": "...", "sources": ["notes.txt"]}`.

#### `app/schemas/document.py` — upload/list response shapes

The uploaded file itself is received by FastAPI as an `UploadFile`, not as JSON. Use schemas to describe the JSON response after it has been processed:

Use these response models in `app/schemas/document.py`:

```python
# Define the JSON response structures for document uploads and listings.
from pydantic import BaseModel


# Describe the response after a file is indexed.
class UploadResponse(BaseModel):
    filename: str
    chunks: int


# Describe one file in the document list.
class DocumentInfo(BaseModel):
    filename: str
    chunks: int
```

The upload response tells the frontend which file was indexed and how many chunks were created. `DocumentInfo` is one item returned by the document-list endpoint.

#### `app/models/document.py` — one chunk inside the app

This is a small Python data model, not a SQLAlchemy database table. It gives each piece of text a clear shape before the service converts it to the LangChain `Document` that Chroma stores:

Use this dataclass in `app/models/document.py` to represent one text chunk:

```python
# Represent one chunk of source text with its filename and position.
from dataclasses import dataclass


# Represent one text chunk before it is stored in Chroma.
@dataclass
class DocumentChunk:
    text: str
    source: str
    chunk_index: int
```

For example, one chunk could have the text `"RAG retrieves useful context..."`, source `"notes.txt"`, and index `0`. Chroma stores the actual chunk text, metadata, and vector.

#### `app/services/rag.py` — the RAG steps

Put the document/AI work here. Create this file with the following code:

This service code handles chunking, Chroma storage, hybrid retrieval, and Ollama generation:

```python
# Index documents, retrieve matching chunks, and generate answers.
import re
from collections import defaultdict
from pathlib import Path
from uuid import uuid4

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.models.document import DocumentChunk

# Choose local Ollama models and a folder for Chroma's persistent data.
CHAT_MODEL = "gemma3:1b"
EMBEDDING_MODEL = "nomic-embed-text"
OLLAMA_BASE_URL = "http://localhost:11434"
CHROMA_DIR = Path(__file__).resolve().parents[2] / "data" / "chroma"
COLLECTION_NAME = "study_notes"
_vector_store = None


def get_vector_store():
    # Create one reusable connection to the local Chroma collection.
    global _vector_store
    if _vector_store is None:
        embeddings = OllamaEmbeddings(
            model=EMBEDDING_MODEL,
            base_url=OLLAMA_BASE_URL,
        )
        _vector_store = Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=embeddings,
            persist_directory=str(CHROMA_DIR),
        )
    return _vector_store


def index_text(filename: str, text: str) -> int:
    # Split long notes into smaller pieces with a little overlap.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=100,
    )
    pieces = splitter.split_text(text)
    chunks = [
        DocumentChunk(text=piece, source=filename, chunk_index=index)
        for index, piece in enumerate(pieces)
    ]
    # Convert app models to LangChain documents with searchable metadata.
    documents = [
        Document(
            page_content=chunk.text,
            metadata={"source": chunk.source, "chunk_index": chunk.chunk_index},
        )
        for chunk in chunks
    ]
    # Chroma asks Ollama to embed and stores each document chunk.
    get_vector_store().add_documents(
        documents,
        ids=[str(uuid4()) for _ in documents],
    )
    return len(chunks)


def list_documents() -> list[dict[str, str | int]]:
    # Count the stored chunks by their original filename.
    stored = get_vector_store().get(include=["metadatas"])
    counts: dict[str, int] = {}
    for metadata in stored["metadatas"]:
        filename = metadata.get("source", "Unknown file")
        counts[filename] = counts.get(filename, 0) + 1
    return [
        {"filename": filename, "chunks": count}
        for filename, count in sorted(counts.items())
    ]


def tokenize(text: str) -> set[str]:
    # Extract lowercase words for the simple keyword search.
    return set(re.findall(r"\w+", text.lower()))


def documents_key(document: Document) -> tuple[str, str, str]:
    # Give the same chunk one identity across both search result lists.
    return (
        document.metadata.get("source", ""),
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
```

In this file:

1. `get_vector_store()` opens the same local Chroma collection each time.
2. `index_text()` splits one file, makes embeddings through Ollama, and saves the chunks.
3. `hybrid_search()` combines Chroma's semantic matches and simple keyword matches using reciprocal rank fusion.
4. `answer_question()` builds a prompt from the best chunks and calls the Ollama chat model.

The code uses a small keyword-overlap search rather than a separate BM25 package or cross-encoder. This keeps the Week 6 hybrid retrieval idea visible and easy to modify.

Create `sample_docs/python_notes.txt` with a few paragraphs. This example gives you something to upload before you try your own notes:

Paste this sample text into `sample_docs/python_notes.txt`:

```text
Python functions are reusable blocks of code. Define a function with the def keyword. A function can accept parameters and return a result.

Lists store ordered items and can be changed after they are created. Dictionaries store key-value pairs, such as a student's name and score.

An embedding represents text as a list of numbers. Texts with related meaning tend to have embeddings that are close together. Cosine similarity compares the direction of two vectors.

Retrieval-augmented generation, or RAG, retrieves useful text from documents and then gives that text to a language model as context. The model should answer from the retrieved context rather than inventing facts.
```

Create `.gitignore` in the project root so local environments, installed frontend packages, and the local vector database are not committed:

Put these ignore rules in the root `.gitignore` file:

```gitignore
# Python environment and caches.
.venv/
venv/
__pycache__/
*.py[cod]
.pytest_cache/
# Local Chroma database.
data/
# Installed frontend packages and build output.
frontend/node_modules/
frontend/dist/
```

#### `app/routers/documents.py` — upload and list endpoints

Create an `APIRouter` with prefix `/documents`. It should have:

- `POST /api/documents`: receive `UploadFile`, check that it is `.txt` or `.md`, read its text, call the RAG service to index it, and return `UploadResponse`.
- `GET /api/documents`: ask the service for the indexed file names and chunk counts, then return a list of `DocumentInfo`.

The router should not split text, create embeddings, or call Ollama itself. Those steps belong in the service. Put this in `app/routers/documents.py`:

This router validates uploaded files and exposes the upload and document-list endpoints:

```python
# Handle document upload and listing HTTP requests.
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.schemas.document import DocumentInfo, UploadResponse
from app.services.rag import index_text, list_documents

router = APIRouter(prefix="/documents", tags=["documents"])
MAX_UPLOAD_BYTES = 2 * 1024 * 1024


# Validate and index one uploaded text or Markdown file.
@router.post("", response_model=UploadResponse, status_code=201)
def upload_document(file: UploadFile = File(...)):
    filename = Path(file.filename or "").name
    if not filename.lower().endswith((".txt", ".md")):
        raise HTTPException(status_code=400, detail="Upload a .txt or .md file.")

    content = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Files must be 2 MB or smaller.")

    # Decode the upload as UTF-8 before passing it to the RAG service.
    try:
        text = content.decode("utf-8").strip()
    except UnicodeDecodeError as error:
        raise HTTPException(
            status_code=400,
            detail="The file must contain UTF-8 text.",
        ) from error

    if not text:
        raise HTTPException(status_code=400, detail="The file is empty.")

    # Index the document and return how many chunks were created.
    chunk_count = index_text(filename, text)
    return UploadResponse(filename=filename, chunks=chunk_count)


# Return indexed filenames and the number of chunks for each.
@router.get("", response_model=list[DocumentInfo])
def get_documents():
    return list_documents()
```

#### `app/routers/chat.py` — ask a question

Create an `APIRouter` with prefix `/chat` and a `POST` endpoint. FastAPI validates the JSON body as `ChatRequest`. The route calls the service with the question and returns `ChatResponse`.

This router validates a question, calls the RAG service, and returns its answer:

```python
# Handle chat requests and return answers from the RAG service.
from fastapi import APIRouter, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.rag import answer_question

router = APIRouter(prefix="/chat", tags=["chat"])


# Validate the question, call the RAG service, and return its response.
@router.post("", response_model=ChatResponse)
def ask_question(request: ChatRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Enter a question.")

    try:
        answer, sources = answer_question(question)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    return ChatResponse(answer=answer, sources=sources)
```

Together with the `/api` prefix in `main.py`, this route is available at `POST /api/chat`.

#### `app/main.py` — start and connect the API

Create the `FastAPI` app here, add the health route, and connect the routers. Keep upload, search, and Ollama logic out of this file.

Use this as the complete contents of `app/main.py`:

```python
# Create the FastAPI application.
from fastapi import FastAPI
from app.routers.chat import router as chat_router
from app.routers.documents import router as documents_router

app = FastAPI(title="Study Notes Q&A")

# Provide a quick endpoint to check whether the API is running.
@app.get("/api/health")
def health():
    return {"status": "ok"}

# Add the document and chat routes under the /api prefix.
app.include_router(documents_router, prefix="/api")
app.include_router(chat_router, prefix="/api")
```

When you run `python -m uvicorn app.main:app --reload`, Python starts Uvicorn from the active virtual environment. Uvicorn then looks for the variable named `app` in this file.

### Step 4: Start and check the API

After creating the backend files above, start FastAPI from the project root with the virtual environment active:

Run this command to start the API with automatic reload while you edit Python files:

```bash
# Start the API server from the project root.
python -m uvicorn app.main:app --reload
```

Check <http://localhost:8000/api/health>. It should return `{"status":"ok"}`. Open <http://localhost:8000/docs> to see the upload, document-list, and chat endpoints and try them without the React page.

### Step 5: Build the React page

Install the Vite starter dependencies:

Run these commands from the project root to install the React packages:

```bash
# Install the React and Vite packages from package.json.
cd frontend
npm install
```

#### What goes in each frontend file

- `frontend/index.html`: the HTML page Vite serves. Keep the `<div id="root"></div>` element; React renders the app inside it.
- `frontend/src/main.jsx`: the React entry point. It finds `root` and renders the `App` component. You normally set this up once and rarely change it.
- `frontend/src/App.jsx`: the page and its interactions. Keep the first version in one component: upload control, document list, chat messages, question form, loading state, and error message.
- `frontend/src/App.css`: styles for the page components. It should not contain API calls or RAG logic.
- `frontend/src/index.css`: global styles such as the page font, background, and default element spacing.
- `frontend/vite.config.js`: development-server settings, including the `/api` proxy to FastAPI.
- `frontend/package.json`: created by Vite. It lists React/Vite dependencies and commands such as `npm run dev` and `npm run build`.

Vite creates `frontend/index.html` for you. Make sure it still has a root element and loads `src/main.jsx`:

The essential HTML elements Vite needs are:

```html
<!-- React renders the app inside this element. -->
<div id="root"></div>
<!-- Load the JavaScript entry point that mounts the React app. -->
<script type="module" src="/src/main.jsx"></script>
```

The React app does **not** import the Python `DocumentChunk` model or the Python schemas. The two sides communicate over HTTP: React sends JSON or a file, and FastAPI sends JSON back.

#### Configure the API proxy

Put this in `frontend/vite.config.js`. It lets the browser call `/api/...` on Vite while Vite forwards those requests to FastAPI:

Use this Vite configuration to proxy frontend API calls to the local backend:

```javascript
// Forward local API requests from Vite to the FastAPI server.
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
});
```

#### Minimal frontend styles

Put global defaults in `frontend/src/index.css`:

Use these global styles for the page defaults and responsive sizing:

```css
/* Set app-wide colors, fonts, and box sizing. */
:root {
  font-family: system-ui, sans-serif;
  color: #202820;
  background: #f4f6f2;
  font-synthesis: none;
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  min-width: 320px;
}

button,
input {
  font: inherit;
}
```

Put page styles in `frontend/src/App.css`:

Use these styles to lay out the document list and chat area:

```css
/* Center the app and arrange the document library beside the chat. */
.page {
  max-width: 1000px;
  margin: 0 auto;
  padding: 32px 20px;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h1 {
  margin: 6px 0;
}

.eyebrow,
.muted {
  color: #687568;
}

.layout {
  display: grid;
  grid-template-columns: minmax(220px, 1fr) 2fr;
  gap: 16px;
}

.panel {
  padding: 20px;
  border: 1px solid #dce3db;
  border-radius: 10px;
  background: white;
}

.library label,
.library input {
  display: block;
  margin: 10px 0;
}

.document-list {
  padding: 0;
  list-style: none;
}

.document-list li {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  padding: 10px 0;
  border-bottom: 1px solid #edf0ec;
}

.document-list span,
.message small {
  color: #687568;
  font-size: 0.85rem;
}

.messages {
  min-height: 280px;
  max-height: 440px;
  overflow-y: auto;
}

.message {
  margin: 12px 0;
  padding: 12px;
  border-radius: 8px;
  background: #f4f6f2;
}

.message p {
  white-space: pre-wrap;
}

.message.user {
  background: #e8f0e8;
}

.question-form {
  display: flex;
  gap: 8px;
  margin-top: 16px;
}

.question-form input {
  flex: 1;
  min-width: 0;
  padding: 10px;
}

.question-form button {
  padding: 10px 16px;
}

.error {
  color: #a12622;
}

/* Stack the panels on narrow screens. */
@media (max-width: 650px) {
  .layout {
    grid-template-columns: 1fr;
  }
}
```


#### Complete minimal `frontend/src/App.jsx`

Replace the Vite starter component with this working first version. It keeps UI state in React and sends requests to FastAPI; it does not call Ollama directly:

Paste this complete component into `frontend/src/App.jsx`:

```jsx
// Import React state hooks and this page's component styles.
import { useEffect, useState } from "react";
import "./App.css";

// Send an HTTP request and turn API errors into visible messages.
async function apiRequest(url, options = {}) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message =
      typeof data.detail === "string"
        ? data.detail
        : "The request failed. Check that the API is running.";
    throw new Error(message);
  }
  return data;
}

export default function App() {
  // Keep the UI state in React; the backend remains the source of indexed files.
  const [documents, setDocuments] = useState([]);
  const [messages, setMessages] = useState([]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function refreshDocuments() {
    // Load the current document list from FastAPI.
    const result = await apiRequest("/api/documents");
    setDocuments(result);
  }

  // Load documents when the page first opens.
  useEffect(() => {
    refreshDocuments().catch((requestError) => setError(requestError.message));
  }, []);

  // Upload a selected file and refresh the list after indexing.
  async function uploadFile(event) {
    const input = event.currentTarget;
    const file = input.files?.[0];
    if (!file) return;

    setLoading(true);
    setError("");
    try {
      const formData = new FormData();
      formData.append("file", file);
      const result = await apiRequest("/api/documents", {
        method: "POST",
        body: formData,
      });
      await refreshDocuments();
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          text: `Added ${result.filename}. Created ${result.chunks} chunks.`,
        },
      ]);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
      input.value = "";
    }
  }

  // Send a question to FastAPI and display its answer and sources.
  async function askQuestion(event) {
    event.preventDefault();
    const text = question.trim();
    if (!text || loading) return;

    setMessages((current) => [...current, { role: "user", text }]);
    setQuestion("");
    setLoading(true);
    setError("");
    try {
      const result = await apiRequest("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: text }),
      });
      setMessages((current) => [
        ...current,
        { role: "assistant", text: result.answer, sources: result.sources },
      ]);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  // Render the document library, conversation, errors, and question form.
  return (
    <main className="page">
      <header className="page-header">
        <p className="eyebrow">LOCAL DOCUMENT Q&A</p>
        <h1>Study Notes Chat</h1>
        <p>Upload notes, then ask questions using their content.</p>
      </header>

      <div className="layout">
        {/* Upload notes and show which files are indexed. */}
        <aside className="panel library">
          <h2>Your documents</h2>
          <label htmlFor="document-file">Choose a .txt or .md file</label>
          <input
            id="document-file"
            type="file"
            accept=".txt,.md,text/plain,text/markdown"
            onChange={uploadFile}
            disabled={loading}
          />
          {documents.length === 0 ? (
            <p className="muted">No documents uploaded yet.</p>
          ) : (
            <ul className="document-list">
              {documents.map((document) => (
                <li key={document.filename}>
                  <strong>{document.filename}</strong>
                  <span>{document.chunks} chunks</span>
                </li>
              ))}
            </ul>
          )}
        </aside>

        {/* Show chat messages and submit new questions. */}
        <section className="panel chat">
          <h2>Ask your notes</h2>
          <div className="messages" aria-live="polite">
            {messages.length === 0 && (
              <p className="muted">
                Upload a document, then ask a question about it.
              </p>
            )}
            {messages.map((message, index) => (
              <article className={`message ${message.role}`} key={index}>
                <strong>{message.role === "user" ? "You" : "Assistant"}</strong>
                <p>{message.text}</p>
                {message.sources?.length > 0 && (
                  <small>Sources: {message.sources.join(", ")}</small>
                )}
              </article>
            ))}
            {loading && <p className="muted">Working…</p>}
          </div>

          {error && <p className="error" role="alert">{error}</p>}

          <form className="question-form" onSubmit={askQuestion}>
            <input
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Ask a question about your notes"
              aria-label="Your question"
              maxLength={1000}
              disabled={loading || documents.length === 0}
            />
            <button
              type="submit"
              disabled={loading || documents.length === 0 || !question.trim()}
            >
              Ask
            </button>
          </form>
        </section>
      </div>
    </main>
  );
}
```

This component owns only display state and HTTP requests. It does not create embeddings, search Chroma, or call Ollama; those tasks happen in the backend.

#### Connect the React entry point last

Now that `App.jsx` and `index.css` exist, use this as the complete contents of `frontend/src/main.jsx`. It mounts the component into the HTML root:

```jsx
// Mount the root React component and load the global styles.
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
import "./index.css";

createRoot(document.getElementById("root")).render(<App />);
```

### Step 6: Try the full flow

Run the API from the project directory:

In the first terminal, activate the environment and start FastAPI:

```bash
# In the first terminal, activate the environment and run FastAPI.
source .venv/bin/activate
python -m uvicorn app.main:app --reload
```

From the repository root, run the React app in a second terminal:

In the second terminal, start Vite:

```bash
# In a second terminal at the repository root, start the React app.
cd 15.OLLAMA_RAG_CHAT/frontend
npm run dev
```

Test the app in this order so you can locate problems more easily:

1. Open <http://localhost:8000/api/health>. Confirm that it returns `{"status":"ok"}`.
2. Open <http://localhost:8000/docs>. Upload `sample_docs/python_notes.txt` using `POST /api/documents`.
3. Use `GET /api/documents` in the docs page and check that the file and chunk count appear.
4. Use `POST /api/chat` with `{"question":"What does cosine similarity compare?"}`.
5. Open the Vite URL and repeat the upload and question from the React page.
6. Ask a question whose answer is not in the sample notes and check that the model says it cannot find the answer in the notes.

You can test the API without the UI too:

Use this command to upload the sample notes directly to FastAPI:

```bash
# Upload a sample notes file to the API.
curl -F "file=@sample_docs/python_notes.txt" http://localhost:8000/api/documents
```

Use this command to submit a question directly to the chat endpoint:

```bash
# Ask the API a question about the indexed notes.
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"What does cosine similarity compare?"}'
```

List the indexed files and their chunk counts:

Call this endpoint to see which files have been indexed:

```bash
# List indexed filenames and chunk counts.
curl http://localhost:8000/api/documents
```

The upload response should contain the filename and chunk count. The chat response should contain an answer and a list of source filenames.

After confirming the app works in your browser, check that the frontend can build:

Run the production build command from the `frontend/` directory:

```bash
# Build the React app to check that the frontend compiles.
cd frontend
npm run build
```

## Common problems

### Ollama connection refused

Make sure the Ollama app is open. If you installed the command-line version and it is not already running, start it in another terminal:

Start Ollama's local server with this command if the desktop app has not already started it:

```bash
# Start Ollama's local model server when it is not already running.
ollama serve
```

Keep that terminal open while using the app.

### Ollama says a model is missing

Check the names installed locally:

Run this command to list the Ollama models available on your machine:

```bash
# Show the models currently installed in Ollama.
ollama list
```

Install the defaults if they are missing:

Download either model if it is not listed:

```bash
# Download any missing local models.
ollama pull gemma3:1b
ollama pull nomic-embed-text
```

The model names in `app/services/rag.py` must match the installed names.

### Python says a package or `app` module is missing

Run commands from the `15.OLLAMA_RAG_CHAT` project directory, activate `.venv`, and install the requirements:

Use these commands from the project root to reactivate the environment and reinstall the Python dependencies:

```bash
# Activate the project environment and reinstall its Python dependencies.
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Start Uvicorn from that same project directory so `app.main:app` can be imported.

### The browser says it cannot reach the API

Check that Uvicorn is still running at `http://localhost:8000` and that the proxy in `frontend/vite.config.js` points to that same address. Restart Vite after changing its configuration.

### Upload is rejected

The first version only accepts non-empty UTF-8 `.txt` and `.md` files up to 2 MB. PDF and Word files are intentionally out of scope.

### An answer does not match the notes

Try a more specific question and confirm that the relevant text is in the uploaded file. RAG retrieves a few chunks; it cannot answer from text that was not uploaded or retrieved. The chat model may still make mistakes, so compare its answer with the displayed source.

### I uploaded a changed file but old results still appear

Uploads are added to the local Chroma collection; this simple version does not replace an earlier upload with the same filename. To start fresh, stop the API and remove the project's `data/chroma/` folder, then upload the files again. This permanently deletes the locally indexed chunks and vectors.

## Keep the scope small

For this first version, support only plain text and Markdown, use one local Chroma collection, and keep chat history in the browser only. Skip PDF parsing, user accounts, authentication, deployment, agents, and cloud services. Those can be later projects.

Once the basic flow works, make one change at a time: adjust chunk size, try a different top-k, or compare the answer quality with and without keyword results.
