import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pinecone import Pinecone

load_dotenv()

gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index(os.getenv("PINECONE_INDEX_NAME"))

def ask_rag(question: str):
    # 1. Convert the user's question into a 1536-dim vector
    embed_response = gemini_client.models.embed_content(
        model="gemini-embedding-001",
        contents=question,
        config=types.EmbedContentConfig(output_dimensionality=1536)
    )
    query_vector = embed_response.embeddings[0].values

    # 2. Search Pinecone for the top 3 most relevant chunks
    search_results = index.query(
        vector=query_vector,
        top_k=5,
        include_metadata=True
    )

    # 3. Extract the text and page citations from Pinecone's matches
    context_chunks = []
    sources = set()

    for match in search_results["matches"]:
        metadata = match["metadata"]
        context_chunks.append(metadata["text"])
        sources.add(f"{metadata['source']} (Page {int(metadata['page'])})")

    context = "\n\n".join(context_chunks)
    print("RETRIEVED CONTEXT:\n", context)

    # 4. Build a strict grounding prompt to prevent hallucinations
    prompt = f"""You are a clinical operations and medical billing assistant.
Answer the question strictly using ONLY the provided context below.
If the answer is not in the context, reply exactly: "Information not found in approved SOPs."

Context:
{context}

Question: {question}
"""

    # 5. Generate the grounded answer using Gemini
    llm_response = gemini_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return {
        "answer": llm_response.text,
        "sources": list(sources)
    }