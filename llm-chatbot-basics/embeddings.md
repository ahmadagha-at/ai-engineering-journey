# Embeddings und semantische Suche

## Grundlagen

Ein **Embedding** ist ein Vektor, also eine geordnete Reihe von Zahlen, die für einen Text berechnet wird. Ein Vektor wie `[1, 0]` hat zwei Koordinaten und kann als Pfeil gezeichnet werden. Bei einem Text-Embedding werden üblicherweise viel mehr Koordinaten verwendet. Verglichen wird das Muster der Zahlen im ganzen Vektor. Dadurch können Texte miteinander in Beziehung gebracht werden, obwohl in ihnen unterschiedliche Wörter vorkommen.

Für einen solchen Vergleich kann die **Kosinus-Ähnlichkeit** verwendet werden. Dabei wird der Winkel zwischen zwei Vektoren betrachtet. Je ähnlicher die Richtungen sind, desto größer ist der Wert.

| Richtung der Vektoren | Beispiel | Kosinus-Ähnlichkeit |
|---|---|---:|
| Gleiche Richtung | `[1, 0]` und `[2, 0]` | 1 |
| Rechter Winkel | `[1, 0]` und `[0, 1]` | 0 |
| Entgegengesetzte Richtung | `[1, 0]` und `[-1, 0]` | −1 |

Bei der **semantischen Suche** werden Suchanfrage und vorhandene Texte in vergleichbare Vektoren umgewandelt. Anschließend werden die Texte anhand ihrer Ähnlichkeit zur Anfrage bewertet. So kann beispielsweise ein Satz über Fahrzeuge als Treffer für eine Frage zum Reisen gefunden werden. [Sentence Transformers zur semantischen Suche](https://sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)

## Ablauf in embeddings.py

In [embeddings.py](embeddings.py) wird `all-MiniLM-L6-v2` mit `SentenceTransformer(...)` geladen. Für jeden Text werden mit diesem Modell **384 Zahlen** berechnet. Die Modelldateien können beim ersten Start von Hugging Face geladen werden. Die Embeddings werden anschließend lokal berechnet. [Modellkarte zu all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)

### 1. Wörter umwandeln und paarweise vergleichen

Mit `vectors = model.encode(texts)` wird für jedes der fünf Wörter ein Vektor erzeugt. Die Ausgabe `Vektor-Form: (5, 384)` steht für fünf Zeilen mit je 384 Zahlen. Die Reihenfolge der Zeilen entspricht der Reihenfolge von `texts`.

```mermaid
flowchart LR
    Words["texts: fast, quick, human, person, slow"] --> Encode["model.encode(texts)"]
    Encode --> Vectors["vectors: 5 Zeilen mit je 384 Zahlen"]
    Vectors --> Preview["vectors[0][:5]: die ersten 5 Zahlen für fast"]
    Vectors --> Pair["util.cos_sim: zwei vollständige Vektoren werden verglichen"]
```

Mit `vectors[0]` wird der Vektor für `fast` ausgewählt. Durch `[:5]` werden nur die ersten fünf Zahlen der Zeile angezeigt. Für `util.cos_sim(vectors[0], vectors[1])` werden beide vollständigen Vektoren verglichen. Da genau ein Paar verglichen wird, hat das Ergebnis eine Zeile und eine Spalte, zum Beispiel `tensor([[0.6516]])`. [Sentence Transformers zu cos_sim](https://sbert.net/docs/package_reference/util/similarity.html#sentence_transformers.util.similarity.cos_sim)

| Wörter | Ähnlichkeit aus einem lokalen Lauf |
|---|---:|
| `fast` und `quick` | 0,6516 |
| `fast` und `human` | 0,3440 |
| `human` und `person` | 0,7567 |
| `fast` und `slow` | 0,7471 |

Auch Gegensätze wie `fast` und `slow` können in ähnlichen Zusammenhängen verwendet werden, etwa bei der Beschreibung von Geschwindigkeit. Der hohe Wert zeigt hier eine Nähe im Raum dieses Modells. Ob zwei Wörter in einem Satz austauschbar sind, wird anhand ihrer Bedeutung im Satz beurteilt.

### 2. Die Frage mit den vier Sätzen vergleichen

In `documents` werden vier mögliche Treffer gespeichert. Die Frage steht in `query`. Mit `model.encode(..., convert_to_tensor=True)` werden beide als PyTorch-Tensoren zurückgegeben. Ein Tensor ist ein Zahlenfeld, das beispielsweise einen einzelnen Vektor oder mehrere Vektoren enthalten kann.

```mermaid
flowchart LR
    Q["query wird zu 1 Vektor"] --> Compare["cos_sim: 1 Zeile mit 4 Werten"]
    D["documents werden zu 4 Vektoren"] --> Compare
    Compare --> Scores["[0] entnimmt die Zeile als scores"]
    Scores --> Best["argmax findet den Index des besten Treffers"]
    Scores --> Rank["zip und sorted erstellen die Rangliste"]
```

1. Durch `util.cos_sim(query_vector, document_vectors)[0]` wird ein Wert pro Satz berechnet. Mit `[0]` wird die einzige Zeile aus dem Ergebnis geholt. `scores[2]` gehört daher zu `documents[2]`, dem Satz über Fahrzeuge.
2. Mit `scores.argmax().item()` wird die Position des größten Werts als Python-Zahl gespeichert. Für dieses Beispiel ergibt sich der Index `2`. Mit `documents[best_index]` wird später der zugehörige Satz ausgegeben.
3. Für die Rangliste wird `scores` mit `.tolist()` in eine Python-Liste umgewandelt. Durch `zip(scores.tolist(), documents)` wird jeder Wert mit dem zugehörigen Satz gepaart. Mit `sorted(..., reverse=True)` werden die Paare nach dem Wert absteigend sortiert. In der Schleife werden die Werte mit `.3f` auf drei Nachkommastellen formatiert.

```text
Question: What can I use to travel?
0.474 — A vehicle can transport people.
0.208 — A car needs fuel to drive.
0.116 — Bananas are a sweet fruit.
-0.095 — A dog is a loyal animal.
Best match: A vehicle can transport people.
Similarity: 0.47445765137672424
```

Als bester Treffer wird immer der Satz mit dem höchsten Wert gewählt. Selbst bei einer unpassenden Frage würde damit einer der vier Sätze angezeigt werden. Bei **RAG** (*Retrieval-Augmented Generation*) werden gefundene Texte anschließend als Kontext an ein Sprachmodell übergeben. In diesem Skript wird der Suchschritt mit der Rangliste abgeschlossen.
