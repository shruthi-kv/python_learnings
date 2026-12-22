from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

def generate_embedding(text : str):
    return model.encode(text)

def generate_embeddings(texts : list[str]):
    return model.encode(texts)