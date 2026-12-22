from app.embeddings import generate_embedding, generate_embeddings
from app.similarity import cosine_similarity


def retrieval_documents(query, documents, k=3):
    if k <= 0:
        raise ValueError("K must be greater than zero")

    if not documents:
        return []

    query_embeddings = generate_embedding(query)
    document_embeddings =generate_embeddings(documents)

    results = []

    for document, document_embeddings in zip(
        documents,document_embeddings
    ):
        score = cosine_similarity(
            query_embeddings,
            document_embeddings
        )
        results.append((document, score))

    results.sort(key=lambda item:item[1], reverse=True)

    return results[:k]

# documents = [
#     "New collection dropped this week on zara",
#     "my health is important"
# ]

# query = "i love shopping"

documents = [
    "I love shopping for clothes and accessories.",
    "Zara has launched its latest fashion collection.",
    "I enjoy buying dresses from online stores.",
    "Eating healthy food is important for good health.",
    "Regular exercise helps maintain physical fitness."
]

query = "I love shopping"

results = retrieval_documents(query, documents, k=3)

for document, score in results:
    print(f"score: {score :.4f}")
    print(f"document: {document}")
    print("-" * 40)