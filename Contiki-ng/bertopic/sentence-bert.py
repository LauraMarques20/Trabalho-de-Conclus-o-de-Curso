from sentence_transformers import SentenceTransformer
import json
import numpy as np

with open("archivesBertopic/documents.json", "r", encoding="utf-8") as f:
    documents = json.load(f)

# Preparação dos embeddings
sentence_model = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = sentence_model.encode(documents, show_progress_bar=True)

np.save("archivesBertopic/embeddings.npy", embeddings)

#Salvar data dos embeddings 
embeddings = np.load("archivesBertopic/embeddings.npy")
data = {
    "shape": list(embeddings.shape),
    "dtype": str(embeddings.dtype),
    "first_embedding_sample": embeddings[0][:10].tolist(),
}

with open("archivesBertopic/embeddingData.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
