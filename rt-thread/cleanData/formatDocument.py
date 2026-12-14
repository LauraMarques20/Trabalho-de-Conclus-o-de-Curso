import json
import os
import utils.repository as repository
from cleanData.cleanArtefact import formatWithRegex, getEnglishText
from cleanData.joinArtefact import joinPullRequest, joinDiscussion, joinIssue

def formatDocument(document, type):
    docs = []
    with open(document, "r", encoding="utf-8") as f:
        for line in f:
            item = json.loads(line)
            if type == "issue":
                joinedItem = joinIssue(item)
            elif type == "pull_request":
                joinedItem = joinPullRequest(item)
            elif type == "discussion":
                joinedItem = joinDiscussion(item)
            if joinedItem == "":
                continue
            formattedItem = formatWithRegex(joinedItem)
            docs.append(formattedItem)
    languageFiltered = getEnglishText(docs)

    return languageFiltered;

def main():
    documents = {
            "issue": f"{repository.OWNER}/issues.jsonl",
            "pull_request": f"{repository.OWNER}/pull_requests.jsonl",
            "discussion": f"{repository.OWNER}/discussions.jsonl"
        }

    os.makedirs("cleaned_data", exist_ok=True)
    for doc in documents:
        docs = formatDocument(documents[doc], doc)
        with open(f"cleaned_data/{doc}.json", "w", encoding="utf-8") as f:
           json.dump(docs, f, ensure_ascii=False, indent=4)
        with open(f"cleaned_data/{doc}_stats.json", "w", encoding="utf-8") as f:
              json.dump({"total": len(docs)}, f, ensure_ascii=False, indent=4)

if __name__ == "__main__":
    main()