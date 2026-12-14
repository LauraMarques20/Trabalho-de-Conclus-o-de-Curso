import json
import os 

archives = [
    "cleaned_data/issue.json",
    "cleaned_data/pull_request.json",
    "cleaned_data/discussion.json"
]

documents = []

for file in archives:
    with open(file, "r", encoding="utf-8") as f:
        documents.extend(json.load(f))

print(f"Total de documentos: {len(documents)}")
os.makedirs("archivesBertopic", exist_ok=True)

with open("archivesBertopic/documents.json", "w", encoding="utf-8") as f:
    json.dump(documents, f, ensure_ascii=False, indent=2)