from app.embeddings import generate_embeddings
from app.similarity import cosine_similarity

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


    vector_a = [3,4]
    vector_b = [4,3]
    vector_c = [1,2]

    print("answer----",cosine_similarity(vector_a, vector_b))
    print("answer----",cosine_similarity(vector_a, vector_c))