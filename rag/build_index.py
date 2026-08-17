import json, glob
from sentence_transformers import SentenceTransformer
import chromadb

model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("rto_services")

def load_and_index():
    docs, ids, metadatas = [], [], []
    for path in glob.glob("data/raw/*.json"):
        with open(path, encoding="utf-8") as f:
            record = json.load(f)
        text = (
            f"Service: {record['service_name']}. "
            f"Eligibility: {record['eligibility']} "
            f"Documents required: {', '.join(record['documents_required'])} "
            f"Steps: {' -> '.join(record['application_steps'])} "
            f"Fee: {record.get('fee', 'not specified')}"
        )
        docs.append(text)
        ids.append(record["service_id"])
        metadatas.append({
            "service_name": record["service_name"],
            "state": record["state"],
            "confidence": record.get("confidence", "unknown")
        })
    embeddings = model.encode(docs).tolist()
    collection.add(documents=docs, embeddings=embeddings, ids=ids, metadatas=metadatas)
    print(f"Indexed {len(docs)} services: {[m['service_name'] for m in metadatas]}")

if __name__ == "__main__":
    load_and_index()