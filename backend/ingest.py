
import pymupdf
import chromadb
from sentence_transformers import SentenceTransformer

PDF_PATH = "KLH_Document.pdf"
DB_PATH = "chroma_db"
COLLECTION_NAME = "klh_regulations"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


def extract_text():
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

    print("Loading embedding model...")
    model = SentenceTransformer("all-MiniLM-L6-v2")

    client = chromadb.PersistentClient(path=DB_PATH)

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME
    )

    print("Generating embeddings and storing data...")

    for i, chunk in enumerate(chunks):
        embedding = model.encode(chunk["text"]).tolist()

        collection.upsert(
            ids=[f"chunk_{i}"],
            documents=[chunk["text"]],
            embeddings=[embedding],
            metadatas=[{"page": chunk["page"]}]
        )

    print("Ingestion completed successfully!")
    print("Total stored chunks:", collection.count())


if __name__ == "__main__":
    main()
