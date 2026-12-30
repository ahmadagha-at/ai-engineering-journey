# Chatbot und strukturierte Antworten

## Grundlagen

Ein **Sprachmodell** (LLM, *Large Language Model*) wird mit Text oder mit mehreren Nachrichten als Eingabe aufgerufen. Aus dieser Eingabe wird schrittweise eine Antwort erzeugt. Über eine **API** wird der Auftrag von einem Programm an einen Dienst gesendet. Hier wird OpenRouter verwendet, um ein Sprachmodell über eine HTTP-Anfrage aufzurufen. Die Daten werden im **JSON-Format** übertragen. Ein JSON-Objekt enthält benannte Felder und Werte, etwa `{"name": "Max", "age": 25}`.

Bei einem **Chat** gehören zu jeder Nachricht eine Rolle und ein Inhalt. Die Rollen zeigen dem Modell, wofür der jeweilige Text gedacht ist.

| Rolle | Bedeutung | Beispiel |
|---|---|---|
| `system` | Allgemeine Anweisung an das Modell | Kurze Antworten auf Deutsch |
| `user` | Eingabe oder Frage | „Ich heiße Lara.“ |
| `assistant` | Frühere Antwort des Modells | „Hallo, Lara!“ |

Damit bei einer Folgefrage auf frühere Inhalte Bezug genommen werden kann, werden relevante Nachrichten erneut mitgeschickt. Die Länge der Anfrage wird in **Tokens** gemessen. Ein Token kann beispielsweise ein Wortteil oder ein Satzzeichen sein. Das **Kontextfenster** bezeichnet den verfügbaren Platz für Eingabe und Ausgabe eines Modellaufrufs. Auch wenige sehr lange Nachrichten können viel Platz beanspruchen. [OpenRouter zu Kontextfenster und Tokens](https://openrouter.ai/docs/guides/overview/models)

Mit **Streaming** wird eine Antwort schon während ihrer Erzeugung in Teilen geliefert. Bei einer **strukturierten Ausgabe** wird eine Antwort in einer festgelegten Form angefordert. Dafür kann mit einem **JSON Schema** angegeben werden, welche Felder erwartet werden und welchen Datentyp sie haben. Bei einer Person kann beispielsweise eine Ganzzahl für das Alter verlangt werden. [OpenRouter zu Streaming](https://www.openrouter.ai/docs/api_reference/streaming) · [OpenRouter zu Structured Outputs](https://openrouter.ai/docs/guides/features/structured-outputs)

## Ablauf in foundation.py

In [foundation.py](foundation.py) wird zuerst ein Chat im Terminal ausgeführt. Nach `exit` wird die Chat-Schleife verlassen und eine separate Anfrage zum Auslesen von Personendaten ausgeführt. Für beide Teile wird `api_key_01` aus der `.env` im Projektordner geladen. Der Schlüssel wird im HTTP-Header `Authorization` als Bearer-Token übermittelt.

### 1. Nachrichten für den Chat zusammenstellen

Zu Beginn wird in `messages` die Systemnachricht für kurze Antworten auf Deutsch gespeichert. Jede weitere Eingabe wird mit der Rolle `user` angehängt. Beim Senden wird der folgende Ausschnitt aus der Liste verwendet.

```python
"messages": messages[:1] + messages[1:][-12:],
```

Mit `messages[:1]` wird die Systemnachricht ausgewählt. Mit `messages[1:][-12:]` werden bis zu zwölf der jüngsten Nachrichten aus dem Chat ausgewählt, einschließlich der aktuellen Eingabe. Eine Frage und die zugehörige Antwort zählen als zwei Nachrichten. Die vollständige Liste bleibt im Arbeitsspeicher, während ältere Nachrichten aus der gesendeten Auswahl herausfallen können.

```mermaid
sequenceDiagram
    participant App as Python-Skript
    participant API as OpenRouter
    Note over App: Eingabe wird gespeichert: Ich heiße Lara.
    App->>API: Systemanweisung und erste Eingabe
    API-->>App: Antwortteile treffen ein
    Note over App: Antwort wird zusammengesetzt und gespeichert
    Note over App: Folgefrage wird angehängt: Wie heiße ich?
    App->>API: Systemanweisung, Verlauf und Folgefrage
    API-->>App: Der Name kann aus dem Verlauf übernommen werden
```

Im JSON der Chat-Anfrage wird außerdem `temperature` auf `0.2` gesetzt. Bei einer niedrigen Temperatur werden wahrscheinlichere Fortsetzungen stärker bevorzugt. Die gewünschte Kürze wird über die Systemanweisung vorgegeben. [OpenRouter zu Temperature](https://openrouter.ai/docs/api_reference/parameters#temperature)

### 2. Antwortteile lesen und speichern

Mit `"stream": True` im JSON wird die schrittweise Antwort angefordert. Mit `stream=True` in `requests.post()` wird die HTTP-Antwort beim Eintreffen gelesen. Nach der Prüfung des HTTP-Status werden in der Schleife die Zeilen mit `data:` verarbeitet. `[DONE]` markiert das Ende des Streams.

1. Aus `choices[0].delta.content` wird der neu hinzugekommene Text gelesen. Er wird Zeichen für Zeichen ausgegeben. Die Pause von `0.01` Sekunden pro Zeichen wird durch `time.sleep()` im Skript erzeugt.
2. Jeder Textteil wird in `assistant_parts` gesammelt. Mit `"".join(assistant_parts)` wird daraus die vollständige Antwort gebildet und als `assistant`-Nachricht an `messages` angehängt.
3. Aus `usage` werden bei Verfügbarkeit die Eingabetokens (`prompt_tokens`), Ausgabetokens (`completion_tokens`) und die Gesamtzahl (`total_tokens`) ausgegeben. Da `reasoning` aktiviert wird, können modellabhängig auch Tokens für Zwischenschritte in der Ausgabezählung enthalten sein. Im Terminal wird der Text aus `delta.content` angezeigt. [OpenRouter zu Reasoning-Tokens](https://www.openrouter.ai/docs/guides/best-practices/reasoning-tokens)

### 3. Personendaten als JSON auslesen

Nach `exit` wird dem Modell der Beispielsatz über Max übergeben. Diese Anfrage enthält den Extraktionsauftrag als eigene `user`-Nachricht. Unter `response_format` wird das Schema `person_info` angefordert.

| Einstellung im Schema | Bedeutung |
|---|---|
| `properties` | `name` und `profession` sollen Text sein, `age` eine ganze Zahl. |
| `required` | Alle drei Felder müssen vorhanden sein. |
| `additionalProperties: False` | Weitere Felder werden ausgeschlossen. |
| `strict: True` | Für unterstützte Modelle wird die Einhaltung des Schemas verlangt. |

```mermaid
flowchart LR
    Input["Beispielsatz über Max"] --> Request["Anfrage mit JSON Schema"]
    Request --> Response["Äußere API-Antwort"]
    Response --> Content["JSON-Text im Feld content"]
    Content --> Result["Python-Dictionary person"]
```

Als Modellinhalt wird beispielsweise `{"name": "Max", "age": 25, "profession": "software developer"}` zurückgegeben. Mit `response.json()` wird zuerst die äußere API-Antwort dekodiert. Darin wird der JSON-Text unter `choices[0]["message"]["content"]` gefunden. Dieser Text wird mit `json.loads(person_json)` in das Dictionary `person` umgewandelt. Unter `person["age"]` ist dadurch die Zahl `25` verfügbar. Mit dem Schema wird die Form überprüfbar gemacht. Die inhaltliche Richtigkeit muss anhand des Ausgangssatzes beurteilt werden.
