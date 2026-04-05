import os
import requests

url = "https://api.openai.com/v1/chat/completions"
api_key = os.environ["OpenAI_Key"]

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}

def call_chat_completions(messages):
    payload = {
        "model": "gpt-4o-mini",
        "messages": messages,
        "temperature": 0.3
    }

    resp = requests.post(url, headers=headers, json=payload)
    data = resp.json()

    return data["choices"][0]["message"]["content"]