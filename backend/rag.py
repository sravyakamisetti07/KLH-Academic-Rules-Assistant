
import os

import chromadb
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
DB_PATH = "chroma_db_gemini"
COLLECTION_NAME = "klh_regulations_gemini"

TOP_K = int(os.getenv("RAG_TOP_K", "12"))
MAX_DISTANCE = float(os.getenv("RAG_MAX_DISTANCE", "1.5"))

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSIONS = 768


def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing.")

    return genai.Client(api_key=api_key)


client = get_gemini_client()

db_client = chromadb.PersistentClient(path=DB_PATH)

collection = db_client.get_collection(
    name=COLLECTION_NAME
)

print("ChromaDB collection loaded successfully.")
print("Total stored chunks:", collection.count())
print("Embedding model:", EMBEDDING_MODEL)
print("Top K:", TOP_K)
print("Maximum distance:", MAX_DISTANCE)


def generate_query_embedding(question):

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=question.strip(),
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=EMBEDDING_DIMENSIONS
        )
    )

    if not response.embeddings:
        raise RuntimeError("Gemini returned no query embedding.")

    return response.embeddings[0].values


def retrieve_context(question, top_k=None):

    if not question or not question.strip():
        return []

    if collection.count() == 0:
        return []

    if top_k is None:
        top_k = TOP_K

    # Generate question embedding using Gemini
    question_embedding = generate_query_embedding(question)

    # Retrieve relevant document chunks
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

        if distance > MAX_DISTANCE:
            continue

        context.append({
            "text": document,
            "page": int(page),
            "distance": distance
        })

    # Sort by relevance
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
