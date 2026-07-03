import json
import os
import numpy as np
import faiss

from sentence_transformers import SentenceTransformer


from google import genai

import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

FAISS_K=10
TOP_K = 5

EMBEDDING_FOLDER = "embeddings"


print("Loading embedding model...")

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

print("Embedding model loaded successfully.")

client = genai.Client(
    api_key=GEMINI_API_KEY
)

print("Gemini client initialized.")



with open(
    "documents.json",
    "r",
    encoding="utf-8"
) as f:

    documents = json.load(f)

print(len(documents))

print("Loading FAISS index...")


index = faiss.read_index(
    "faiss_index.bin"
)

print(
    f"Loaded {index.ntotal} vectors."
)

print(f"Documents loaded: {len(documents)}")
print(f"Vectors in FAISS: {index.ntotal}")

while True:

    query = input(
        "\nAsk Question (type 'exit' to quit): "
    )

    if query.lower() == "exit":

        print("Goodbye!")
        break

    query_embedding = embedding_model.encode(
        query
    )

    query_embedding = np.array(
    [query_embedding]
 ).astype("float32")

    faiss.normalize_L2(
    query_embedding
 )

    scores, indices = index.search(
    query_embedding,
    FAISS_K
 )

    results = []

    for score, idx in zip(
    scores[0],
    indices[0]
 ):

     doc = documents[idx]

     results.append({

        "score": float(score),

        "scheme_name":
            doc["scheme_name"],

        "file_name":
            doc["file_name"],

        "chunk_text":
            doc["chunk_text"]
    })
           

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    if len(results) == 0:

         print( "\nNo relevant information found.")

         continue


    context = ""

    for result in results[:TOP_K]:

          context += (
            f"Scheme Name: {result['scheme_name']}\n"
        )

          context += (result["chunk_text"] )

          context += "\n\n"


    prompt = f"""
        You are an AI-powered Government Scheme Assistant.

    Rules:
    1. Use ONLY the provided context.
    2. Never invent information.
    3. If information is unavailable, reply:
    Information not found in the provided documents.
    4. Mention scheme names whenever possible.
    5. Use bullet points when appropriate.

    Context:
    {context}

    Question:
    {query}

    Answer:
    """


    # Gemini Call
    try:

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        print("\n" + "=" * 60)
        print("FINAL RAG ANSWER")
        print("=" * 60)

        print(response.text)

        print("\n" + "=" * 60)
        print("SOURCES")
        print("=" * 60)

        for i, result in enumerate(results[:TOP_K]):

            print(
                f"\n{i+1}. {result['scheme_name']}"
            )

            print(
                f"Similarity Score: {result['score']:.4f}"
            )

            print(
                f"File: {result['file_name']}"
            )

        print("\n" + "=" * 60)


    except Exception as e:

        print("\nGemini service unavailable.")

        print("\nReason:")
        print(e)

        print("\n" + "=" * 60)
        print("RETRIEVED INFORMATION")
        print("=" * 60)

        print(context)
    
        continue





