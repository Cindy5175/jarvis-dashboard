import os
import requests

api_key = os.environ.get("NVIDIA_API_KEY", "").strip()
modelo = os.environ.get("NVIDIA_MODEL", "meta/llama-3.1-70b-instruct").strip()

resp = requests.post(
    "https://integrate.api.nvidia.com/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    },
    json={
        "model": modelo,
        "messages": [{"role": "user", "content": "¿Qué es el ADN en dos líneas?"}],
        "temperature": 0.3,
    },
    timeout=20,
)
print("HTTP:", resp.status_code)
print("BODY:", resp.text[:500])


