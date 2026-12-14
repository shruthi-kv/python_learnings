# RAG from Scratch -- Mini Search Engine

A beginner-friendly project to understand the core retrieval concepts
behind Retrieval-Augmented Generation (RAG), using **plain Python** and
sentence embeddings.

The goal is to build a small semantic search engine that: 1. Reads a
collection of text documents. 2. Converts each document into an
embedding. 3. Converts a user's query into an embedding. 4. Measures
similarity using cosine similarity. 5. Retrieves the **Top-K** most
relevant documents. 6. Optionally sends the retrieved context to an LLM
to generate an answer.

> **Learning rule:** Implement the retrieval logic yourself. Do not use
> LangChain, LlamaIndex, FAISS, or ChromaDB for the core Week 4
> exercises.

------------------------------------------------------------------------

## 1. Learning objectives

By completing this project, you will learn how to:

-   Understand what text embeddings are and why they are useful.
-   Generate embeddings with Sentence Transformers.
-   Calculate cosine similarity using plain Python.
-   Rank documents by similarity.
-   Implement Top-K retrieval.
-   Generate document embeddings once and reuse them for multiple
    searches.
-   Handle common edge cases such as empty inputs, zero vectors, invalid
    `k`, and mismatched vector dimensions.
-   Pass retrieved context to an LLM as the foundation of a simple RAG
    pipeline.

------------------------------------------------------------------------

## 2. What is RAG?

**RAG** stands for **Retrieval-Augmented Generation**.

A RAG application retrieves relevant information from a collection of
documents and supplies that information to a language model when
generating an answer.

For example, imagine that your application has notes about Python,
FastAPI, SQLAlchemy, and React.

A user asks:

> How do I create an API using Python?

The application searches the documents, retrieves the most relevant
ones, and can then send those documents and the question to an LLM.

### Basic RAG workflow

``` text
                 DOCUMENT INGESTION
                 ------------------
                 Read text documents
                         |
                         v
                 Generate embeddings
                         |
                         v
                 Store documents + vectors
                         |
                         |
USER QUERY               |          RETRIEVAL
----------               |          ---------
Enter a question         |          Generate query embedding
       |                 |                    |
       v                 |                    v
                         +----------> Compare vectors
                                              |
                                              v
                                      Calculate similarity
                                              |
                                              v
                                      Rank by similarity
                                              |
                                              v
                                      Retrieve Top-K
                                              |
                                              v
                                      Add context to prompt
                                              |
                                              v
                                      LLM generates an answer
```

This project focuses mainly on **embeddings, cosine similarity, and
Top-K retrieval**. The LLM integration is an optional final exercise.

------------------------------------------------------------------------

## 3. Project structure

This is the project's **eventual** structure, not a checklist to complete
before you start. Add each folder or file only when an exercise first
needs it; earlier exercises can stay in a small standalone script.

``` text
RAG_FROM_SCRATCH/
│
├── app/
│   ├── __init__.py
│   ├── embeddings.py
│   ├── similarity.py
│   ├── retrieval.py
│   └── main.py
│
├── data/
│   └── documents.txt
│
├── .gitignore
├── requirements.txt
└── README.md
```

You can also keep the initial Day 1 experiments in separate files, such
as `embeddings_demo.py` and `similarity_demo.py`, while learning.

### File responsibilities

  -----------------------------------------------------------------------
  File                                Responsibility
  ----------------------------------- -----------------------------------
  `embeddings.py`                     Load the embedding model and
                                      convert text into vectors

  `similarity.py`                     Implement cosine similarity using
                                      plain Python

  `retrieval.py`                      Compare the query with documents
                                      and return the Top-K results

  `main.py`                           Run the search application

  `data/documents.txt`                Store the sample documents

  `requirements.txt`                  List project dependencies
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 4. Prerequisites

You should have:

-   Basic Python knowledge: functions, lists, loops, imports, and
    exceptions.
-   Basic understanding of FastAPI and Pydantic (helpful, but not
    required for this CLI project).
-   Completed the previous LLM API learning exercises (needed only for
    the optional LLM integration).

Python 3.10 or later is recommended.

------------------------------------------------------------------------

## 5. Set up the project

### Step 1: Create and enter the project directory

``` bash
mkdir RAG_FROM_SCRATCH
cd RAG_FROM_SCRATCH
```

### Step 2: Create a virtual environment

On macOS or Linux:

``` bash
python3 -m venv venv
source venv/bin/activate
```

On Windows PowerShell:

``` powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

Create `requirements.txt`:

``` text
sentence-transformers
```

Install the dependency:

``` bash
pip install -r requirements.txt
```

The first time you load the embedding model, it may download model
files. An internet connection is needed for the initial download.

Create project folders and files incrementally as you reach the
corresponding exercises below. You do not need to create the full
structure in advance.

------------------------------------------------------------------------

## 6. Day 1 -- Generate text embeddings

### What is an embedding?

An **embedding** is a numerical vector that represents information such
as text. An embedding model maps text with related meanings to vectors
that are often close together in the model's vector space.

For example:

``` text
"I love programming."
"I enjoy coding."
"I like cooking."
```

The first two sentences have related meanings, while the third is about
a different activity.

Illustrative vectors:

``` python
text_1 = [0.82, 0.45, 0.12]
text_2 = [0.79, 0.48, 0.15]
text_3 = [0.10, 0.20, 0.91]
```

These are made-up values for illustration, not actual model output. Real
embedding models usually return vectors with many more dimensions.

### Generate embeddings with Sentence Transformers

Create `app/embeddings.py`:

``` python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")


def generate_embedding(text: str):
    return model.encode(text)


def generate_embeddings(texts: list[str]):
    return model.encode(texts)
```

Create a small experiment:

``` python
from app.embeddings import generate_embeddings

sentences = [
    "I love programming.",
    "I enjoy coding.",
    "I like cooking."
]

embeddings = generate_embeddings(sentences)

for sentence, embedding in zip(sentences, embeddings):
    print("Text:", sentence)
    print("Vector:", embedding)
    print("Dimensions:", len(embedding))
    print("-" * 40)
```

Run it from the project root:

``` bash
python -m app.embeddings
```

If you use the experiment as a separate file, run that file instead.

### Practice tasks

-   [ ] Generate embeddings for at least three sentences.
-   [ ] Print the vectors and their dimensions.
-   [ ] Try sentences with similar meanings.
-   [ ] Try sentences with different meanings.
-   [ ] Observe the vector output.

**Key takeaway:** Embeddings represent text as numbers so that
mathematical comparisons can be performed on them.

------------------------------------------------------------------------

## 7. Day 2 -- Implement cosine similarity

### What is cosine similarity?

Cosine similarity compares the direction of two vectors. It is commonly
used to compare text embeddings.

For non-zero vectors, the score ranges from `-1` to `1`:

    Score Interpretation
  ------- --------------------------
      `1` Same direction
      `0` Perpendicular directions
     `-1` Opposite directions

The formula is:

``` text
cosine_similarity(A, B) =
    dot_product(A, B) / (magnitude(A) * magnitude(B))
```

Where:

-   **Dot product:** Multiply corresponding values and add the results.
-   **Magnitude:** The length of a vector.
-   **Cosine similarity:** The dot product divided by the product of the
    two magnitudes.

### Implement it using plain Python

Create `app/similarity.py`:

``` python
import math


def cosine_similarity(vector_a, vector_b):
    if len(vector_a) != len(vector_b):
        raise ValueError("Vectors must have the same dimensions.")

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(
        sum(a * a for a in vector_a)
    )

    magnitude_b = math.sqrt(
        sum(b * b for b in vector_b)
    )

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)
```

Test it:

``` python
from app.similarity import cosine_similarity

vector_a = [0.82, 0.45, 0.12]
vector_b = [0.79, 0.48, 0.15]
vector_c = [0.10, 0.20, 0.91]

print(cosine_similarity(vector_a, vector_b))
print(cosine_similarity(vector_a, vector_c))
```

The first pair should have a higher similarity score than the second
pair.

### Practice tasks

-   [ ] Understand the dot product.
-   [ ] Understand vector magnitude.
-   [ ] Implement cosine similarity without NumPy.
-   [ ] Compare similar and dissimilar vectors.
-   [ ] Test zero vectors.
-   [ ] Test vectors with different dimensions.

**Key takeaway:** Cosine similarity gives a numerical score that can
help rank documents by how closely their embeddings match a query
embedding.

------------------------------------------------------------------------

## 8. Day 3 -- Implement Top-K retrieval

### What is Top-K retrieval?

Top-K retrieval returns the `K` documents with the highest similarity
scores for a query.

For example, suppose a user asks:

> How do I create an API using Python?

The application compares the query embedding with every document
embedding.

Illustrative scores:

  Document               Similarity
  -------------------- ------------
  Python basics                0.45
  FastAPI tutorial             0.92
  SQLAlchemy setup             0.61
  React introduction           0.18
  Building REST APIs           0.87

If `K = 3`, the application returns:

1.  FastAPI tutorial -- `0.92`
2.  Building REST APIs -- `0.87`
3.  SQLAlchemy setup -- `0.61`

### Implement retrieval

Create `app/retrieval.py`:

``` python
from app.embeddings import generate_embedding, generate_embeddings
from app.similarity import cosine_similarity


def retrieve_documents(query, documents, k=3):
    if k <= 0:
        raise ValueError("k must be greater than zero.")

    if not documents:
        return []

    query_embedding = generate_embedding(query)
    document_embeddings = generate_embeddings(documents)

    results = []

    for document, document_embedding in zip(
        documents, document_embeddings
    ):
        score = cosine_similarity(
            query_embedding,
            document_embedding
        )

        results.append((document, score))

    results.sort(key=lambda item: item[1], reverse=True)

    return results[:k]
```

Try it with:

``` python
documents = [
    "Python is a programming language.",
    "FastAPI is a Python framework used to build APIs.",
    "SQLAlchemy is an ORM used to interact with databases.",
    "React is a JavaScript library for building user interfaces.",
    "REST APIs allow applications to communicate."
]

query = "How can I create APIs using Python?"

results = retrieve_documents(query, documents, k=3)

for document, score in results:
    print(f"Score: {score:.4f}")
    print(f"Document: {document}")
    print("-" * 40)
```

### Understand the four main steps

1.  Generate an embedding for the user's query.
2.  Generate embeddings for the documents.
3.  Calculate cosine similarity between the query and each document.
4.  Sort the scores in descending order and return the first `K`
    results.

### Practice tasks

-   [ ] Retrieve the top 3 documents.
-   [ ] Change `k` to 1, 2, and 5.
-   [ ] Try different queries.
-   [ ] Observe how the ranking changes.
-   [ ] Return both the document and its similarity score.

------------------------------------------------------------------------

## 9. Day 4 -- Improve the retrieval implementation

In the Day 3 version, every search creates embeddings for all the
documents again. That repeats work even when the documents have not
changed. In Day 4, you will create the document embeddings once, save
them in an in-memory index, and reuse them for searches.

### Step 1 -- Create the index

Open `app/retrieval.py`. Keep the imports at the top of the file, then
add this function. It pairs each document's text with its embedding:

``` python
def index_documents(documents):
    if not documents:
        return []

    embeddings = generate_embeddings(documents)

    return [
        {"text": text, "embedding": embedding}
        for text, embedding in zip(documents, embeddings)
    ]
```

For example, one index entry will look like this:

``` python
{"text": "FastAPI builds APIs.", "embedding": [...]}
```

The `...` represents the vector returned by the embedding model; you do
not need to create the vector yourself.

### Step 2 -- Search the saved index

Add this function below `index_documents`. It creates an embedding for
the query, compares it with the saved document embeddings, then returns
the highest-scoring results:

``` python
def search_index(query, index, k=3):
    if k <= 0:
        raise ValueError("K must be greater than zero")

    if not index:
        return []

    query_embedding = generate_embedding(query)
    results = []

    for item in index:
        score = cosine_similarity(
            query_embedding,
            item["embedding"]
        )
        results.append((item["text"], score))

    results.sort(key=lambda result: result[1], reverse=True)
    return results[:k]
```

The imports already used for Day 3 provide `generate_embedding`,
`generate_embeddings`, and `cosine_similarity`. `k` controls how many
results are returned; for example, `k=2` returns at most two.

### Step 3 -- Try two searches

Add this example at the bottom of the file, replacing the Day 3 demo
while you try Day 4:

``` python
documents = [
    "FastAPI is a Python framework for building APIs.",
    "SQLAlchemy helps Python applications work with databases.",
    "React is a JavaScript library for building user interfaces.",
]

# Build the index once, before searching.
index = index_documents(documents)

queries = [
    "How do I build a web API in Python?",
    "How can I connect my application to a database?",
]

for query in queries:
    print(f"\nQuery: {query}")
    for text, score in search_index(query, index, k=2):
        print(f"{score:.4f}  {text}")
```

Run the file the same way you ran the Day 3 example. You should see two
results for each query, ordered by score. The API question should rank
the FastAPI document highly, and the database question should rank the
SQLAlchemy document highly. Exact scores may differ.

### Why this reuses work

`index_documents()` calls `generate_embeddings()` once, before the
search loop. Each call to `search_index()` calls `generate_embedding()`
for the new query, but uses the saved document vectors. This means
searching again does not regenerate the document embeddings.

### Practice tasks

-   [ ] Try `k=1`, `k=2`, and `k=5`.
-   [ ] Add another document and rebuild the index.
-   [ ] Try an empty document list and `k=0`.
-   [ ] Compare this version with Day 3: document embeddings should be
    generated for every Day 3 search, but only once when building the
    Day 4 index.

For this exercise, storing the vectors in a Python list is sufficient. A
vector database is not required.

------------------------------------------------------------------------

## 10. Day 5 -- Practice live coding

The goal is to implement the retrieval logic in **5--10 minutes**,
without looking at your previous solution.

### Problem 1 -- Find the most similar vector

Given a query vector and a list of document vectors, return the document
vector with the highest cosine similarity.

``` python
query = [1, 0, 1]

documents = [
    [1, 0, 0],
    [1, 0, 1],
    [0, 1, 0]
]
```

Expected: The second document vector.

### Problem 2 -- Implement Top-K retrieval

Write this function:

``` python
def top_k_retrieval(query, documents, k):
    pass
```

Requirements:

-   Calculate cosine similarity.
-   Rank the documents by similarity.
-   Return the top `K` documents and their scores.

### Problem 3 -- Handle edge cases

Update your implementation to handle:

-   Empty document lists.
-   `K` greater than the number of documents.
-   Zero vectors.
-   Mismatched vector dimensions.
-   `K` equal to zero or negative.

### Suggested live-coding approach

1.  Explain the input and expected output.
2.  Write the cosine similarity function.
3.  Calculate the score for every document.
4.  Sort the results.
5.  Return the first `K` results.
6.  Test one normal case and one edge case.

------------------------------------------------------------------------

## 11. Day 6 -- Connect retrieval to an LLM (optional)

You have already learned how to call an LLM API. Now combine that
knowledge with your retrieval function.

### Example user question

> How do I create a REST API using Python?

### Example retrieved context

``` text
1. FastAPI is a Python framework for building APIs.
2. FastAPI uses Pydantic for request validation.
3. Uvicorn is an ASGI server used to run FastAPI applications.
```

Pass the retrieved context and the user's question to your LLM:

``` python
prompt = f"""
Answer the user's question using the context below.

Context:
{retrieved_documents}

Question:
{user_question}

If the answer is not present in the context,
say that you don't have enough information.
"""
```

Send this prompt to the LLM using the API integration you built in Week
3.

The resulting flow is:

``` text
User question
     |
     v
Retrieve relevant documents
     |
     v
Add retrieved documents to the prompt
     |
     v
Send prompt to the LLM
     |
     v
Generate an answer
```

**Important:** Retrieval and generation are separate steps. The
retrieval stage finds useful context; the LLM uses that context to
formulate an answer.

------------------------------------------------------------------------

## 12. Day 7 -- Revision and GitHub

Before marking Week 4 complete, make sure you can:

-   [ ] Explain embeddings in your own words.
-   [ ] Generate embeddings using Sentence Transformers.
-   [ ] Explain cosine similarity.
-   [ ] Implement cosine similarity without NumPy.
-   [ ] Implement Top-K retrieval without a framework.
-   [ ] Store and reuse document embeddings.
-   [ ] Handle common edge cases.
-   [ ] Complete a live-coding problem within 10 minutes.
-   [ ] Explain how retrieved context can be passed to an LLM.
-   [ ] Write a clear README and push the project to GitHub.

------------------------------------------------------------------------

## 13. Interview and concept revision

Try answering these questions without looking at your notes:

1.  What is an embedding?
2.  Why do we convert text into embeddings?
3.  Why can't we directly compare two sentences mathematically?
4.  What does cosine similarity measure?
5.  What is a dot product?
6.  What is vector magnitude?
7.  What is Top-K retrieval?
8.  Why do we sort similarity scores in descending order?
9.  What happens if `K` is greater than the number of documents?
10. Why should document embeddings be generated only once?
11. What is the difference between retrieval and generation?
12. How does retrieval help an LLM answer questions using external
    documents?

------------------------------------------------------------------------

## 14. Useful resources

-   [Sentence Transformers documentation](https://www.sbert.net/) --
    Learn how to generate text embeddings.
-   [OpenAI Embeddings
    guide](https://platform.openai.com/docs/guides/embeddings) -- Learn
    about embeddings and their API.
-   [NumPy documentation](https://numpy.org/doc/stable/) -- Useful later
    for numerical and vector operations.

------------------------------------------------------------------------

## 15. What's next?

After completing this project, a natural next step is to learn vector
databases and build a document-search application.

  Week     Topic              Suggested project
  -------- ------------------ --------------------------------
  Week 3   LLM APIs           AI Text Analyzer
  Week 4   RAG from scratch   Mini Search Engine
  Week 5   Vector databases   Document Search using ChromaDB
  Week 6   Complete RAG       Chat with PDF
  Week 7   AI Agents          Tool-calling assistant

**Recommendation:** Do not use ChromaDB, FAISS, LangChain, or LlamaIndex
for the core Week 4 implementation. First understand embeddings, cosine
similarity, and Top-K retrieval using plain Python. These fundamentals
will make the frameworks much easier to understand later.
