import json
import os
import numpy as np

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")

with open(
    "documents.json",
    "r",
    encoding="utf-8"
) as f:

    documents = json.load(f)

print(len(documents))

query = input(
    "\nAsk a question: "
)

query_embedding = model.encode(query)

results = []

for doc in documents:

    embedding_path = os.path.join(
        "embeddings",
        doc["embedding_file"]
    )

    embedding = np.load(
        embedding_path
    )

    similarity_score = cosine_similarity(
        [query_embedding],
        [embedding]
    )[0][0]

    results.append({
        "score": similarity_score,
        "scheme_name": doc["scheme_name"],
        "file_name": doc["file_name"],
        "chunk_text": doc["chunk_text"]
    })

results.sort(
    key=lambda x: x["score"],
    reverse=True
)


TOP_K = 3

print("\n" + "=" * 60)
print("TOP MATCHING CHUNKS")
print("=" * 60)

for i, result in enumerate(results[:TOP_K]):

    print(
        f"\nResult #{i+1}"
    )

    print(
        f"Scheme: {result['scheme_name']}"
    )

    print(
        f"File: {result['file_name']}"
    )

    print(
        f"Similarity Score: {result['score']:.4f}"
    )

    print("\nChunk Content:")

    print(result["chunk_text"])

    print("\n" + "-" * 60)