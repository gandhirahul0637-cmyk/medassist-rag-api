import os
import time
from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from google import genai
from google.genai import types
from pinecone import Pinecone, ServerlessSpec

# 1. Load secret keys from .env
load_dotenv()

gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index_name = os.getenv("PINECONE_INDEX_NAME")

# 2. Automatically create the Pinecone index if it doesn't exist yet
existing_indexes = [idx.name for idx in pc.list_indexes()]
if index_name not in existing_indexes:
    print(f"Creating Pinecone index '{index_name}' (1536 dims, cosine)...")
    pc.create_index(
        name=index_name,
        dimension=1536,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1")
    )
    print("Waiting 10 seconds for the index to become ready...")
    time.sleep(10)

index = pc.Index(index_name)

def ingest_documents(pdf_path: str):
    # 3. Read the PDF page by page
    print(f"Reading PDF: {pdf_path}...")
    reader = PdfReader(pdf_path)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    vectors_to_upsert = []
    chunk_counter = 0

    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if not text:
            continue

        # 4. Split each page into 500-character chunks with 50-char overlap
        chunks = splitter.split_text(text)

        for chunk in chunks:
            # 5. Convert text chunk into a 1536-number vector using Gemini (Free Tier)
            response = gemini_client.models.embed_content(
                model="gemini-embedding-001",
                contents=chunk,
                config=types.EmbedContentConfig(output_dimensionality=1536)
            )
            embedding = response.embeddings[0].values

            # 6. Package the vector with its ID and metadata (text + page number)
            vectors_to_upsert.append({
                "id": f"chunk-{chunk_counter}",
                "values": embedding,
                "metadata": {
                    "text": chunk,
                    "source": pdf_path,
                    "page": page_num
                }
            })
            chunk_counter += 1

    # 7. Upload ("upsert") all vectors into Pinecone in one batch
    print(f"Uploading {len(vectors_to_upsert)} vectors to Pinecone...")
    index.upsert(vectors=vectors_to_upsert)
    print("SUCCESS! All chunks are now stored in Pinecone.")

if __name__ == "__main__":
    ingest_documents("data/sample_billing_sop.pdf")