import requests

payload = {
    "query": "Qual é a sequência básica para bloqueio e etiquetagem?",
    "filters": {"status": "VIGENTE"},
    "top_k": 5,
}

resp = requests.post("http://localhost:8080/search", json=payload, timeout=30)
resp.raise_for_status()
print(resp.json())
