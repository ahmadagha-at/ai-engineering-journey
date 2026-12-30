from sentence_transformers import SentenceTransformer, util

#---------------------------------------------------------
#4 – Embeddings
#---------------------------------------------------------

model = SentenceTransformer('all-MiniLM-L6-v2')

texts = ["fast", "quick", "human", "person", "slow"]
vectors = model.encode(texts)

print("Vektor-Form:", vectors.shape)
print(f"Erste fünf Zahlen für {texts[0]}:", vectors[0][:5])
print(f"Erste fünf Zahlen für {texts[1]}:", vectors[1][:5])
print(f"Erste fünf Zahlen für {texts[2]}:", vectors[2][:5])
print(f"Erste fünf Zahlen für {texts[3]}:", vectors[3][:5])
print(f"Erste fünf Zahlen für {texts[4]}:", vectors[4][:5])

print()

# Berechne die Ähnlichkeit zwischen den Vektoren
similarity = util.cos_sim(vectors[0], vectors[1])
print(f"Ähnlichkeit zwischen {texts[0]} und {texts[1]}:", similarity)

similarity = util.cos_sim(vectors[0], vectors[2])
print(f"Ähnlichkeit zwischen {texts[0]} und {texts[2]}:", similarity)

similarity = util.cos_sim(vectors[2], vectors[3])
print(f"Ähnlichkeit zwischen {texts[2]} und {texts[3]}:", similarity)

similarity = util.cos_sim(vectors[0], vectors[4])
print(f"Ähnlichkeit zwischen {texts[0]} und {texts[4]}:", similarity)

print()

# Semantische Suche
documents = [
    "A car needs fuel to drive.",
    "A dog is a loyal animal.",
    "A vehicle can transport people.",
    "Bananas are a sweet fruit."
]

query = "What can I use to travel?"

document_vectors = model.encode(documents, convert_to_tensor=True)
query_vector = model.encode(query, convert_to_tensor=True)

scores = util.cos_sim(query_vector, document_vectors)[0]
best_index = scores.argmax().item()

print("Question:", query)

ranked_results = sorted(
    zip(scores.tolist(), documents),
    reverse=True
)

for score, document in ranked_results:
    print(f"{score:.3f} — {document}")

print("Best match:", documents[best_index])
print("Similarity:", scores[best_index].item())
