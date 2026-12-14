import time
import requests
import json
import os
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

if not GITHUB_TOKEN:
    raise Exception("Token não encontrado no .env")


GRAPHQL_URL = "https://api.github.com/graphql"

HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Content-Type": "application/json",
}

def runQuery(query, variables=None, attempt=0):

    max_retries = 5
    try:
        response = requests.post(
            GRAPHQL_URL,
            json={"query": query, "variables": variables or {}},
            headers=HEADERS,
        )
    except:
        if attempt < max_retries:
            wait = 2 ** attempt
            print(f"Erro de conexão. Tentativa {attempt + 1}/{max_retries}. Aguardando {wait}s...")
            time.sleep(wait)
            return runQuery(query, variables, attempt + 1)
        raise Exception("Request falhou após várias tentativas de conexão")
    

    if response.status_code != 200:
        if attempt < max_retries:
            wait = 2 ** attempt
            print(f"Erro {response.status_code}. Tentativa {attempt + 1}/{max_retries}. Aguardando {wait}s...")
            time.sleep(wait)
            return runQuery(query, variables, attempt + 1)
        raise Exception(f"Request falhou após {max_retries} tentativas: {response.status_code}")

    data = response.json()

    if "errors" in data:
        raise Exception(json.dumps(data["errors"], indent=2))
    if ("data" in data and data["data"] and "rateLimit" in data["data"]):
        rate = data["data"]["rateLimit"]
        if rate:
            remaining = rate["remaining"]
            resetAt = datetime.fromisoformat(rate["resetAt"].replace("Z", "+00:00"))

            print(f"Rate limit: {remaining} requests restantes, reset em {resetAt.astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}")            
            if remaining <= 100:
                now = datetime.now(timezone.utc)
                wait = (resetAt - now).total_seconds() + 60  
                print(f"Rate limit atingido. Aguardando {wait:.0f}s até {resetAt.astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}")
                time.sleep(wait)
                return runQuery(query, variables)
            
            if remaining < 500:
                print(f"Atenção: apenas {remaining} requests restantes")

    return data["data"]