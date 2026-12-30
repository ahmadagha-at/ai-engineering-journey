from pathlib import Path
from sentence_transformers import SentenceTransformer, util
import os
import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
api_key = os.getenv("api_key_01")

#---------------------------------------------------------
#5 – Rag
#---------------------------------------------------------

#information for rag
information = (Path(__file__).with_name("hotel_info.txt")
               .read_text(encoding="utf-8"))

# Split the information into chunks based on double newlines
chunks = [chunk.strip() for chunk in information.split("\n\n")
          if chunk.strip()]

for index, chunk in enumerate(chunks, start=1):
    print(f"\nChunk {index}:\n{chunk}")

# Create a SentenceTransformer model and encode the chunks into vectors
model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
chunk_vectors = model.encode(chunks, convert_to_tensor=True)

query = "Wie viel kostet ein Doppelzimmer pro Nacht?"
query_vector = model.encode(query, convert_to_tensor=True)

scores = util.cos_sim(query_vector, chunk_vectors)[0]
best_index = scores.argmax().item()

print("Frage:", query)
print("Passender Chunk:", chunks[best_index])
print("Ähnlichkeit:", scores[best_index].item())

#augment the prompt with the best matching chunk
context = chunks[best_index]
messages = [
    {
        "role": "system",
        "content": "Answer using only the provided context. "
                   "If the answer is not there, say you don't know."
    },
    {
        "role": "user",
        "content": f"Context:\n{context}\n\nQuestion: {query}"
    }
]

# Send the request to the OpenRouter API and get the response
response = requests.post(
    url="https://openrouter.ai/api/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    },
    json={
        "model": "deepseek/deepseek-v4.1-flash-1214",
        "messages": messages,
    },
)
response.raise_for_status()

answer = response.json()["choices"][0]["message"]["content"]
print("Antwort:", answer)



