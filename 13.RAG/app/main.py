from app.embeddings import generate_embeddings

sentences = [
    "eat",
    "ate",
]


embeddings = generate_embeddings(sentences)

for sent,emb in zip(sentences, embeddings):
    print("text :" , sent)
    print("vector :",  emb)
    print("dimension :",len(emb))
    print("-" *40)