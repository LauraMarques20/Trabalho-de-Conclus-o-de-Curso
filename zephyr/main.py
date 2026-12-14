import json
import os
import time
from issues import fetchIssues
from pullrequests import fetchPullRequests
from discussions import fetchDiscussions
import utils.repository as repository

def saveJson(filename, data):
    os.makedirs(repository.OWNER, exist_ok=True)
    with open(f"{repository.OWNER}/{filename}", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def loadCheckpoint(name: str) -> set:
    path = f"{repository.OWNER}/.checkpoint_{name}.json"
    try:
        with open(path) as f:
            return set(json.load(f)["done"])
    except FileNotFoundError:
        return set()


def saveCheckpoint(name: str, done: set):
    os.makedirs(repository.OWNER, exist_ok=True)
    path = f"{repository.OWNER}/.checkpoint_{name}.json"
    with open(path, "w") as f:
        json.dump({"done": list(done)}, f)


def collectToJsonl(name: str, generator):
    os.makedirs(repository.OWNER, exist_ok=True)
    jsonPath = f"{repository.OWNER}/{name}.jsonl"
    done = loadCheckpoint(name)
    countSkipped = len(done)
    countNew = 0

    print(f"  Checkpoint: {countSkipped} itens já coletados anteriormente")

    with open(jsonPath, "a", encoding="utf-8") as out:
        for item in generator:
            item_id = str(item.get("number") or item.get("id"))

            if item_id in done:
                print(f"  skip {item_id}")
                continue

            out.write(json.dumps(item, ensure_ascii=False) + "\n")
            out.flush() 

            done.add(item_id)
            saveCheckpoint(name, done)
            countNew += 1

    return countSkipped + countNew


def jsonlToJson(name: str):
    jsonl_path = f"{repository.OWNER}/{name}.jsonl"
    json_path = f"{repository.OWNER}/{name}.json"

    items = []
    with open(jsonl_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)

    print(f"  Convertido: {jsonl_path} → {json_path} ({len(items)} itens)")
    return len(items)


def main():
    os.makedirs(repository.OWNER, exist_ok=True)

    # t0 = time.perf_counter()
    # print("Buscando issues...")
    # totalIssues = collectToJsonl("issues", fetchIssues())
    # print(f"Total de issues: {totalIssues}")
    # saveJson("issues_stats.json", {"issues": totalIssues})
    # print(f"Tempo: {time.perf_counter() - t0:.2f}s")

    # t0 = time.perf_counter()
    # print("Buscando pull requests...")
    # totalPullRequests = collectToJsonl("pull_requests", fetchPullRequests())
    # print(f"Total de pull requests: {totalPullRequests}")
    # saveJson("pull_requests_stats.json", {"pull_requests": totalPullRequests})
    # print(f"Tempo: {time.perf_counter() - t0:.2f}s")

    t0 = time.perf_counter()
    print("Buscando discussions...")
    totalDiscussions = collectToJsonl("discussions", fetchDiscussions())
    print(f"Total de discussions: {totalDiscussions}")
    saveJson("discussions_stats.json", {"discussions": totalDiscussions})
    print(f"Tempo: {time.perf_counter() - t0:.2f}s")

    print("Convertendo arquivos finais...")
    jsonlToJson("issues")
    jsonlToJson("pull_requests")
    jsonlToJson("discussions")


if __name__ == "__main__":
    main()