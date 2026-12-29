import requests
import json
import os
import time
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

api_key = os.getenv("api_key_01")

#---------------------------------------------------------
#1 – Chatbot
#(System, User und Assistant Messages; Conversation History;
# Context Window; Temperature; Streaming; Token Usage)
#---------------------------------------------------------

# The conversation history stays in messages while the program runs: the system message sets the basic rules,
# followed by user messages and assistant replies.
messages = [
  {"role": "system", "content": "Antworte kurz und auf Deutsch."}
]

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
      # Keep the system instruction, but send only the last 12 chat messages,
      # so requests stay smaller during long conversations.
      "messages": messages[:1] + messages[1:][-12:],
      # A low temperature usually makes wording more predictable;
      # it does not directly limit response length or token usage.
      "temperature": 0.2,
      "reasoning": {"enabled": True},
      # The API returns the response in pieces instead of as one complete JSON object.
      "stream": True
    },
    # requests reads the streamed HTTP response in chunks for iter_lines().
    stream=True
  )

  response.raise_for_status()

  assistant_parts = []
  print("Assistent: ", end="", flush=True)

  #to see token total_tokens
  usage = []

  for line in response.iter_lines(decode_unicode=True, chunk_size=1):
    if not line or not line.startswith("data:"):
      continue

    data = line[len("data:"):].strip()
    if data == "[DONE]":
      break

    chunk = json.loads(data)

    if "usage" in chunk:
      usage = chunk["usage"]

    choices = chunk.get("choices", [])
    if not choices:
      continue

    content = choices[0].get("delta", {}).get("content")

    if content:
      for character in content:
        print(character, end="", flush=True)
        time.sleep(0.01)
      assistant_parts.append(content)

  #token output
  if usage:
    print(
      f"\nTokens — Input: {usage.get('prompt_tokens')}, "
      f"Output: {usage.get('completion_tokens')}, "
      f"Total: {usage.get('total_tokens')}"
    )
  else:
    print("\nKeine Usage-Daten im Stream erhalten.")

  print()
  messages.append({"role": "assistant", "content": "".join(assistant_parts)})

#---------------------------------------------------------
# 2 – Structured Outputs
#---------------------------------------------------------

response = requests.post(
    url="https://openrouter.ai/api/v1/chat/completions",
    headers={
      "Authorization": f"Bearer {api_key}",
      "Content-Type": "application/json",
    },
    json={
      "model": "deepseek/deepseek-v4.1-flash-1214",
      "messages": [
        {
          "role": "user",
          "content": "Extract the person's name, age, and profession "
                     "from this sentence: Max is 25 years old and "
                     "works as a software developer.",
        }
      ],
      "reasoning": {"enabled": True},
      "response_format": {
        "type": "json_schema",
        "json_schema": {
          "name": "person_info",
          "strict": True,
          "schema": {
            "type": "object",
            "properties": {
              "name": {"type": "string"},
              "age": {"type": "integer"},
              "profession": {"type": "string"},
            },
            "required": ["name", "age", "profession"],
            "additionalProperties": False,
          },
        },
      }
    },
  )

response.raise_for_status()
person_json = response.json()["choices"][0]["message"]["content"]
person = json.loads(person_json)
print("Structured output:", person)
