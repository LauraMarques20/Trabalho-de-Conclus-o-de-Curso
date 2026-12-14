from umap import UMAP
from hdbscan import HDBSCAN
from bertopic import BERTopic
from sklearn.feature_extraction.text import CountVectorizer
import json
import numpy as np
import os

import pandas as pd
pd.set_option('display.max_rows', None)

with open("archivesBertopic/documents.json", "r", encoding="utf-8") as f:
    documents = json.load(f)

embeddings = np.load("archivesBertopic/embeddings.npy")

umapModel = UMAP(
    n_neighbors=15,
    n_components=10,
    min_dist=0.1,
    random_state=42
)

hdbscanModel = HDBSCAN(
    min_cluster_size=20,
    min_samples=None,
)

vectorizerModel = CountVectorizer(
    stop_words="english"
)

topic_model = BERTopic(
    umap_model=umapModel,
    hdbscan_model=hdbscanModel,
    vectorizer_model=vectorizerModel
)

topics, probs = topic_model.fit_transform(documents, embeddings)

topicInfo = topic_model.get_topic_info()

print(topicInfo)

os.makedirs("resultsBertopic", exist_ok=True)

for topicId in topicInfo["Topic"]:

    representativeWord = topic_model.get_topic(topicId)
    representativeDocs = topic_model.get_representative_docs(topicId)

    caminho_arquivo = os.path.join(
        "resultsBertopic",
        f"topico_{topicId}.txt"
    )

    with open(caminho_arquivo, "w", encoding="utf-8") as arquivo:

        arquivo.write(f"TÓPICO {topicId}\n")
        arquivo.write("-" * 100 + "\n\n")

        arquivo.write("PALAVRAS REPRESENTATIVAS:\n")
        for word, score in representativeWord:
            arquivo.write(f"{word} | {score}\n")

        arquivo.write("\n" + "-" * 100 + "\n\n")

        arquivo.write("DOCUMENTOS REPRESENTATIVOS:\n\n")

        for i, doc in enumerate(representativeDocs, 1):
            arquivo.write(f"Documento {i}:\n")
            arquivo.write(doc + "\n\n")
            arquivo.write("-" * 100 + "\n\n")
