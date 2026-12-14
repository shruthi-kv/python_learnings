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
data/deloitte_overview_summary.pdf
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

In `app/ingest.py`, add the following code. The `# %%` lines divide it
into runnable cells in VS Code. Run each cell in order and inspect its
output before running the next one; do not use **Run All** while learning
the stages. Keep the Python Interactive Window open so variables such as
`documents` and `chunks` remain available between cells.

``` python
# %% 1. Load the PDF and inspect the pages
from langchain_community.document_loaders import PyPDFLoader

loader = PyPDFLoader("data/deloitte_overview_summary.pdf")
documents = loader.load()

print(f"Loaded {len(documents)} page(s)")
if documents:
    print("First page preview:")
    print(documents[0].page_content[:300])

# %% 2. Split the pages and inspect the chunks
from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)
chunks = splitter.split_documents(documents)

print(f"Created {len(chunks)} chunk(s)")
for i, chunk in enumerate(chunks[:3], start=1):
    print(f"\nChunk {i}: {len(chunk.page_content)} characters")
    print(chunk.page_content[:200])
    print(f"Metadata: {chunk.metadata}")

# %% 3. Add metadata and inspect it
for chunk in chunks:
    chunk.metadata["category"] = "backend"
    chunk.metadata["document_type"] = "technical_notes"

if chunks:
    print("\nMetadata for the first chunk:")
    print(chunks[0].metadata)

# %% 4. Store the chunks in ChromaDB
from langchain_chroma import Chroma

from app.embeddings import embeddings

vector_store = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    collection_name="fastapi_knowledge",
    persist_directory="./chroma_db"
)

print(f"Successfully stored {len(chunks)} chunks.")
```

**What to check at each step:**

1.  After cell 1, check that pages loaded and the preview contains text
    from your PDF.
2.  After cell 2, check the number of chunks, their lengths, and the
    printed text. Adjust `chunk_size` or `chunk_overlap` and rerun this
    cell to compare. You should rerun cells in order if you change the
    document-loading cell.
3.  After cell 3, check that the custom metadata appears alongside the
    loader's source and page metadata.
4.  Run cell 4 only after the earlier output looks reasonable. This is
    the first cell that creates embeddings and writes to ChromaDB.

To run a cell in VS Code, use **Run Cell** above the cell or place the
cursor in it and choose **Run Cell**. Running only cells 1 and 2 lets
you preview loading and chunking without creating a vector database.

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
