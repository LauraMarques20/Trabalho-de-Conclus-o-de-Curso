import re
from langdetect import detect
from transformers import pipeline

model_ckpt = "papluca/xlm-roberta-base-language-detection"
LANGUAGE_PIPE = pipeline("text-classification", model=model_ckpt)


def formatWithRegex(item):
    result = item

    # 1. Remove blocos de código cercados (```...```), incluindo bash, raw, etc.
    result = re.sub(r'```[\s\S]*?```', ' ', result)

    # 2. Remove código inline (`código`)
    result = re.sub(r'`[^`\n]*`', ' ', result)

    # 3. Remove comentários HTML e tags HTML soltas
    result = re.sub(r'<!--[\s\S]*?-->', ' ', result)
    result = re.sub(r'<[^>]+>', ' ', result)

    # 4. Remove imagens Markdown ![alt](url)
    result = re.sub(r'!\[.*?\]\(.*?\)', ' ', result)

    # 5. Remove links Markdown [texto](url) -> mantém só o texto âncora
    result = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', result)

    # 6. Remove URLs soltas
    result = re.sub(r'https?://\S+', ' ', result)

    # 7. Remove menções (@usuario) e referências (#123)
    result = re.sub(r'@\w+', ' ', result)
    result = re.sub(r'#\d+', ' ', result)

    # 8. Remove checkboxes de task list (- [ ] ou - [x])
    result = re.sub(r'-\s*\[[xX ]\]\s*', ' ', result)


    return result

def getEnglishText(docs):
    filteredDocs = []
    batch_size = 100

    for i in range(0, len(docs), batch_size):
        batch = docs[i:i+batch_size]
        checkedLanguages = LANGUAGE_PIPE(batch, top_k=1, truncation=True)
        print("+")

        for j, item in enumerate(batch):
            try:
                language = detect(item)
            except Exception:
                continue
            if checkedLanguages[j][0]['label'] == "en" and language == "en":
                filteredDocs.append(item)

    return filteredDocs  




