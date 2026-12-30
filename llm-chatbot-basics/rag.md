# Retrieval-Augmented Generation (RAG)

## Grundlagen

Mit **Retrieval-Augmented Generation** (RAG) wird eine Suche mit einem Sprachmodell verbunden. Zu einer Frage werden zuerst passende Informationen aus einer Quelle gesucht, etwa aus einer Textdatei. Die gefundenen Informationen werden zusammen mit der Frage an das Sprachmodell übergeben. So kann eine Antwort auf Grundlage der bereitgestellten Quelle formuliert werden. [Microsoft Learn zu RAG](https://learn.microsoft.com/en-us/azure/search/retrieval-augmented-generation-overview)

| Schritt | Aufgabe | Beispiel |
|---|---|---|
| **Retrieval** (Suche) | Passende Textabschnitte werden gefunden. | Zur Frage nach dem Doppelzimmer wird der Preisabschnitt gefunden. |
| **Augmentation** (Ergänzung) | Die Frage wird um die gefundenen Texte ergänzt. | Die Preisliste wird als **Kontext** mitgeschickt. |
| **Generation** (Antworterzeugung) | Aus Frage und Kontext wird eine Antwort formuliert. | Als Preis werden 120 Euro pro Nacht genannt. |

Für die Suche wird ein Dokument häufig in kleinere Abschnitte unterteilt. Jeder Abschnitt wird als **Chunk** bezeichnet und kann einzeln ausgewählt werden. Bei der hier verwendeten **semantischen Suche** werden Frage und Abschnitte als **Embeddings** dargestellt. Das sind Zahlenvektoren, die nach ihrer Ähnlichkeit verglichen werden können. Wie dieser Vergleich funktioniert, wird in [embeddings.md](embeddings.md) erklärt.

## Ablauf in rag.py

In [rag.py](rag.py) wird eine fest eingetragene Frage beantwortet. Als Quelle wird [hotel_info.txt](hotel_info.txt) mit fiktiven Angaben zum Hotel Sonnenblick verwendet. Die Suche wird lokal in Python durchgeführt. Zur Antworterzeugung werden die Frage und der ausgewählte Abschnitt an OpenRouter übermittelt.

### 1. Die Datei lesen und in Chunks teilen

Mit `Path(__file__).with_name("hotel_info.txt")` wird die Textdatei neben `rag.py` gefunden. Sie wird mit `read_text(encoding="utf-8")` vollständig eingelesen. So ist für das Auffinden der Datei der Speicherort des Skripts maßgeblich.

Mit `information.split("\n\n")` wird der Text an doppelten Zeilenumbrüchen geteilt. Mit `strip()` werden Leerzeichen und Zeilenumbrüche am Rand entfernt. Leere Teile werden übersprungen. In der vorliegenden Datei entstehen acht Chunks. Mit `enumerate(chunks, start=1)` werden sie zur Kontrolle ab `Chunk 1` nummeriert und im Terminal ausgegeben.

### 2. Den ähnlichsten Abschnitt auswählen

Mit dem mehrsprachigen Modell `paraphrase-multilingual-MiniLM-L12-v2` werden die Chunks und die Frage „Wie viel kostet ein Doppelzimmer pro Nacht?“ in Zahlenvektoren umgewandelt. Pro Text werden 384 Zahlen erzeugt. Durch `convert_to_tensor=True` werden die Vektoren als PyTorch-Zahlenfelder zurückgegeben. [Modellkarte zu paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2)

```mermaid
flowchart LR
    File["hotel_info.txt"] --> Split["8 Chunks werden gebildet"]
    Split --> Chunks["8 Chunk-Vektoren"]
    Question["Frage zum Doppelzimmer"] --> Query["1 Fragevektor"]
    Chunks --> Compare["Kosinus-Ähnlichkeit wird berechnet"]
    Query --> Compare
    Compare --> Select["argmax findet den Index des besten Chunks"]
```

1. Mit `util.cos_sim(query_vector, chunk_vectors)` wird für jeden Chunk ein Ähnlichkeitswert berechnet. Das Ergebnis hat eine Zeile mit acht Werten. Mit `[0]` wird diese Zeile als `scores` entnommen.
2. Mit `scores.argmax().item()` wird die Position des höchsten Werts als Python-Zahl gespeichert. Im lokalen Lauf wurde der Wert `0.5714` gerundet am Index `3` gefunden.
3. Mit `chunks[best_index]` wird der ursprüngliche Text an dieser Position ausgewählt. Weil Listen bei `0` beginnen, entspricht Index `3` dem ausgegebenen `Chunk 4`. Dieser Abschnitt trägt die Überschrift `PREISE PRO NACHT` und enthält die Zeile `- Doppelzimmer: 120 Euro`.

### 3. Den Kontext übergeben und die Antwort ausgeben

Der ausgewählte Text wird in `context` gespeichert. Für den Modellaufruf werden in `messages` zwei Nachrichten erstellt.

| Rolle | Inhalt im Skript |
|---|---|
| `system` | Es sollen ausschließlich die vorliegenden Informationen verwendet werden. Falls die Antwort darin fehlt, soll das Modell dies angeben. |
| `user` | Der ausgewählte Text wird unter `Context:` und die ursprüngliche Frage unter `Question:` eingefügt. |

```mermaid
sequenceDiagram
    participant Python as Python-Skript
    participant API as OpenRouter
    Note over Python: Der Preisabschnitt wird der Frage hinzugefügt
    Python->>API: Systemanweisung, Kontext und Frage
    API-->>Python: Antwort als JSON
    Note over Python: Antworttext wird ausgelesen und angezeigt
```

Der API-Schlüssel `api_key_01` wird aus der `.env` im Projektordner geladen. Mit `requests.post()` wird eine JSON-Anfrage mit den Nachrichten und dem Modell `deepseek/deepseek-v4.1-flash-1214` an OpenRouter gesendet. Mit `response.raise_for_status()` wird der HTTP-Status auf Fehler geprüft. Der Antworttext wird anschließend aus `response.json()["choices"][0]["message"]["content"]` gelesen und unter `Antwort:` ausgegeben. Eine passende Ausgabe wäre `Ein Doppelzimmer kostet 120 Euro pro Nacht.`

### Wovon hängt die Antwort ab?

Mit `argmax()` wird immer genau ein Abschnitt ausgewählt, auch wenn nur schwach passende Abschnitte vorhanden sind. Bei einer Frage nach dem Preis einer Suite könnte beispielsweise der Preisabschnitt gefunden werden, obwohl darin kein Suite-Preis steht. Der Ähnlichkeitswert beschreibt die Nähe zur Frage. Ob die gesuchte Information tatsächlich enthalten ist, ergibt sich aus dem Text. Die Systemanweisung gibt für fehlende Informationen vor, dass dies in der Antwort angegeben werden soll.
