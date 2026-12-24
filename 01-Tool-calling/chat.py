import requests
import json
import os
import time
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

api_key = os.getenv("api_key_01")

messages = []

while True:
  user_input = input("User: ")
  if user_input.lower() == "exit":
    break

  messages.append(
    {"role": "user", "content": user_input},
  )

  response = requests.post(
    url="https://openrouter.ai/api/v1/chat/completions",
    headers={
      "Authorization": f"Bearer {api_key}",
      "Content-Type": "application/json",
    },
    json={
      "model": "deepseek/deepseek-v4.1-flash-1214",
      "messages": messages,
      "reasoning": {"enabled": True},
      "stream": True
    },
    stream=True
  )

  response.raise_for_status()

  assistant_parts = []
  print("Assistent: ", end="", flush=True)

  for line in response.iter_lines(decode_unicode=True, chunk_size=1):
    if not line or not line.startswith("data:"):
      continue

    data = line[len("data:"):].strip()
    if data == "[DONE]":
      break

    chunk = json.loads(data)
    choices = chunk.get("choices", [])
    if not choices:
      continue

    content = choices[0].get("delta", {}).get("content")
    if content:
      for character in content:
        print(character, end="", flush=True)
        time.sleep(0.03)
      assistant_parts.append(content)

  print()
  messages.append({"role": "assistant", "content": "".join(assistant_parts)})