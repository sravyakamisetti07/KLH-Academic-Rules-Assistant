
import time
import os
import pymupdf
import chromadb
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# Configuration
PDF_PATH = "KLH_Document.pdf"
DB_PATH = "chroma_db_gemini"
COLLECTION_NAME = "klh_regulations_gemini"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSIONS = 768


def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing.")

    return genai.Client(api_key=api_key)


def generate_embedding(client, text):
    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=EMBEDDING_DIMENSIONS
        )
    )

    if not response.embeddings:
        raise RuntimeError("Gemini returned no embedding.")

    return response.embeddings[0].values


def extract_text():
    if not os.path.exists(PDF_PATH):
        raise FileNotFoundError(f"PDF not found: {PDF_PATH}")

    doc = pymupdf.open(PDF_PATH)
    pages = []

    for page_number, page in enumerate(doc, start=1):
        text = page.get_text().strip()

        if text:
            pages.append({
                "page": page_number,
                "text": text
            })

    doc.close()
    return pages


def create_chunks(pages):
    chunks = []

    for page in pages:
        text = page["text"]
        start = 0

        while start < len(text):
            end = start + CHUNK_SIZE
            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "page": page["page"]
                })

            start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def main():
    print("Loading PDF...")

    pages = extract_text()
    print(f"Extracted {len(pages)} pages.")

    print("Creating text chunks...")

    chunks = create_chunks(pages)
    print(f"Created {len(chunks)} chunks.")

    print("Connecting to Gemini...")
    client = get_gemini_client()

    db_client = chromadb.PersistentClient(path=DB_PATH)

    # Recreate collection because the embedding model has changed.
    try:
        db_client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass

    collection = db_client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    print("Generating Gemini embeddings...")

    for i, chunk in enumerate(chunks):
        embedding = generate_embedding(
            client,
            chunk["text"]
        )

        collection.add(
            ids=[f"chunk_{i}"],
            documents=[chunk["text"]],
            embeddings=[embedding],
            metadatas=[{"page": chunk["page"]}]
        )
        time.sleep(1.1)

        if (i + 1) % 10 == 0:
            print(f"Processed {i + 1}/{len(chunks)} chunks.")

    print("\nIngestion completed successfully!")
    print("Total stored chunks:", collection.count())
    print("Embedding dimensions:", EMBEDDING_DIMENSIONS)


if __name__ == "__main__":
    main()
