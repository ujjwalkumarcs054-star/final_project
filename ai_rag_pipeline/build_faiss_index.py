import os
import json
import faiss
import numpy as np

EMBEDDING_FOLDER = "embeddings"

all_embeddings = []

for file in os.listdir(EMBEDDING_FOLDER):

    if file.endswith(".npy"):

        embedding = np.load(
            os.path.join(
                EMBEDDING_FOLDER,
                file
            )
        )

        all_embeddings.append(
            embedding
        )

all_embeddings = np.array(
    all_embeddings
).astype("float32")

dimension = all_embeddings.shape[1]

index = faiss.IndexFlatL2(
    dimension
)

index.add(
    all_embeddings
)

faiss.write_index(
    index,
    "faiss_index.bin"
)

print(
    f"Indexed {index.ntotal} vectors"
)