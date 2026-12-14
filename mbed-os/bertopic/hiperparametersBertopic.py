from itertools import product
from umap import UMAP
from hdbscan import HDBSCAN
from bertopic import BERTopic
import json
import numpy as np
import os
import time
import pandas as pd
import gensim.corpora as corpora
from gensim.models.coherencemodel import CoherenceModel
from sklearn.metrics import silhouette_score
from sklearn.feature_extraction.text import CountVectorizer

# Adaptado a partir da issue #90 do repositório BERTopic
def calculateCoherenceCv(topic_model, documents, topics):
    documentsDf = pd.DataFrame({"Document": documents, "Topic": topics})

    documents_per_topic = (
        documentsDf
        .groupby("Topic", as_index=False)
        .agg({"Document": " ".join})
    )
    cleanedDocs = topic_model._preprocess_text(documents_per_topic.Document.values)

    vectorizer = topic_model.vectorizer_model
    analyzer = vectorizer.build_analyzer()

    words = vectorizer.get_feature_names_out()

    tokens = [analyzer(doc) for doc in cleanedDocs]
    dictionary = corpora.Dictionary(tokens)
    corpus = [dictionary.doc2bow(token) for token in tokens]

    topicWords = []
    for topic in range(len(set(topics))-topic_model._outliers):
        words = list(zip(*topic_model.get_topic(topic)))[0]
        words = [word for word in words if word in dictionary.token2id]
        topicWords.append(words)
    topicWords = [words for words in topicWords if len(words) > 0]

    coherenceModel = CoherenceModel(topics=topicWords, 
                                    texts=tokens, 
                                    corpus=corpus,
                                    dictionary=dictionary, 
                                    coherence='c_v',
                                    processes=1
                                    )
    return coherenceModel.get_coherence()

# Adaptado a partir da issue #428 do repositório BERTopic
def calculateSilhouette(topic_model, topics, embeddings):

    umap_embeddings = topic_model.umap_model.transform(embeddings)
 
    indices = [index for index, topic in enumerate(topics) if topic != -1]
    X = umap_embeddings[np.array(indices)]
    labels = [topic for index, topic in enumerate(topics) if topic != -1]
 
    if len(set(labels)) < 2:
        return None
 
    return silhouette_score(X, labels)

def main():
    os.makedirs("archivesBertopic/gridsearch", exist_ok=True)
    resultsPath = "archivesBertopic/gridsearch/resultados.jsonl"

    with open("archivesBertopic/documents.json", "r", encoding="utf-8") as f:
        documents = json.load(f)

    embeddings = np.load("archivesBertopic/embeddings.npy")

    paramGrid = list(product(
        [5, 15, 30],
        [5, 10],
        [0.0, 0.1],
        [10, 15, 20],
        [None, 5]
    ))

    totalCombinations = len(paramGrid)
    print(f"Total de combinações: {totalCombinations}")

    done = set()
    if os.path.exists(resultsPath):
        with open(resultsPath, "r", encoding="utf-8") as f:
            done = {r["run_id"] for r in map(json.loads, f) if r["status"] == "ok"}
    print(f"Já concluídas: {len(done)}")

    initialTime = time.time()

    for run_id, (
        n_neighbors,
        n_components,
        min_dist,
        min_cluster_size,
        min_samples
    ) in enumerate(paramGrid, start=1):

        if run_id in done:
            continue

        params = {
            "run_id": run_id,
            "n_neighbors": n_neighbors,
            "n_components": n_components,
            "min_dist": min_dist,
            "min_cluster_size": min_cluster_size,
            "min_samples": min_samples,
        }

        t0 = time.time()
        try:
            umapModel = UMAP(
                n_neighbors=n_neighbors,
                n_components=n_components,
                min_dist=min_dist,
                random_state=42
            )

            hdbscanModel = HDBSCAN(
                min_cluster_size=min_cluster_size,
                min_samples=min_samples,
            )

            vectorizerModel = CountVectorizer(
                stop_words="english"
            )

            topic_model = BERTopic(
                umap_model=umapModel,
                hdbscan_model=hdbscanModel,
                vectorizer_model=vectorizerModel
            )

            topics, _ = topic_model.fit_transform(documents, embeddings)

            n_topics = len(set(topics)) - topic_model._outliers
            n_outliers = int((np.array(topics) == -1).sum())
            outlierRatio = n_outliers / len(documents)
            status = "ok"
            erro = None

        except Exception as e:
            topics = None
            n_topics = None
            n_outliers = None
            outlierRatio = None
            status = "error"
            erro = str(e)

        bertopicTime = time.time() - t0

        coherence = None
        coherenceError = None
        coherenceTime = None

        if status == "ok" and n_topics is not None and n_topics >= 2:
            t1 = time.time()
            try:
                coherence = calculateCoherenceCv(topic_model, documents, topics)
            except Exception as e:
                coherence = None
                coherenceError = str(e)
            coherenceTime = time.time() - t1

    
        silhouette = None
        silhouetteError = None
        silhouetteTime = None

        if status == "ok" and n_topics is not None and n_topics >= 2:
            t2 = time.time()
            try:
                silhouette = calculateSilhouette(topic_model, topics, embeddings)
            except Exception as e:
                silhouette = None
                silhouetteError = str(e)
            silhouetteTime = time.time() - t2

        resultado = {
            **params,
            "status": status,
            "erro": erro,
            "n_topics": n_topics,
            "n_outliers": n_outliers,
            "outlierRatio": round(outlierRatio, 4) if outlierRatio is not None else None,
            "coherence_cv": coherence,
            "coherenceError": coherenceError,
            "silhouette_score": silhouette,
            "silhouetteError": silhouetteError,
            "bertopicTime_segundos": round(bertopicTime, 2),
            "coherenceTime_segundos": round(coherenceTime, 2) if coherenceTime is not None else None,
            "silhouetteTime_segundos": round(silhouetteTime, 2) if silhouetteTime is not None else None,
            "totalTime": round(bertopicTime + (coherenceTime or 0) + (silhouetteTime or 0), 2,),       
            }

        with open(resultsPath, "a", encoding="utf-8") as f:
            f.write(json.dumps(resultado, ensure_ascii=False) + "\n")

        print(
            f"[{run_id}/{totalCombinations}] "
            f"bertopic={bertopicTime:.2f}s | "
            f"coherence={coherenceTime if coherenceTime is None else f'{coherenceTime:.2f}s'} | "
            f"silhouette={silhouetteTime if silhouetteTime is None else f'{silhouetteTime:.2f}s'} | "
            f"n_topics={n_topics} | outliers={n_outliers} ({outlierRatio if outlierRatio is None else f'{outlierRatio:.1%}'}) | "
            f"coherence_cv={coherence} | silhouette_score={silhouette}"
        )

    totalTime = time.time() - initialTime
    print(f"\nTempo desta rodada: {totalTime/60:.1f} min ({totalTime:.1f}s)")

    
    df = pd.read_json(resultsPath, lines=True, precise_float=True).drop_duplicates("run_id", keep="last")
    df.to_csv(
            "archivesBertopic/gridsearch/resultados.csv", 
            index=False,
            encoding="utf-8-sig",
            sep=";",
            decimal=",",
        )


if __name__ == "__main__":
    main()