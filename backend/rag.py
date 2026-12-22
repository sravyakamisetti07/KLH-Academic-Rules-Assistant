
import os

import chromadb
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Configuration
DB_PATH = "chroma_db"
COLLECTION_NAME = "klh_regulations"

TOP_K = int(os.getenv("RAG_TOP_K", "12"))

# Maximum accepted Chroma distance
MAX_DISTANCE = float(os.getenv("RAG_MAX_DISTANCE", "1.5"))

print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path=DB_PATH)

collection = client.get_collection(name=COLLECTION_NAME)

print("ChromaDB collection loaded successfully.")
print("Total stored chunks:", collection.count())
print("Top K:", TOP_K)
print("Maximum distance:", MAX_DISTANCE)


def retrieve_context(question, top_k=None):

    if not question or not question.strip():
        return []

    if collection.count() == 0:
        return []

    if top_k is None:
        top_k = TOP_K

    # Convert the question into an embedding
    question_embedding = model.encode(
        question.strip()
    ).tolist()

    # Retrieve the most relevant document chunks
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    context = []

    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):

        if not document or not metadata:
            continue

        page = metadata.get("page")

        if page is None:
            continue

        distance = float(distance)

        # Reject chunks that are too distant from the question
        if distance > MAX_DISTANCE:
            continue

        context.append({
            "text": document,
            "page": int(page),
            "distance": distance
        })

    # Sort by relevance (smaller distance = more relevant)
    context.sort(key=lambda item: item["distance"])

    return context


if __name__ == "__main__":

    question = input(
        "Ask a question about KLH regulations: "
    )

    results = retrieve_context(question)

    print("\nRETRIEVED REGULATIONS:\n")

    if not results:
        print("No sufficiently relevant regulations found.")

    for item in results:
        print(f"Page: {item['page']}")
        print(f"Distance: {item['distance']:.4f}")
        print(item["text"])
        print("-" * 50)
