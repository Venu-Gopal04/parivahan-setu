from sentence_transformers import SentenceTransformer
import chromadb

model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("rto_services")

def retrieve(query, k=2):
    q_emb = model.encode([query]).tolist()
    results = collection.query(query_embeddings=q_emb, n_results=k)
    return results

if __name__ == "__main__":
    r = retrieve("what documents do I need to renew my license")
    print(r["documents"])
    print(r["metadatas"])