# Function Calling

## Grundlagen

Beim **Function Calling** wird einem Sprachmodell mitgeteilt, welche Funktionen eine Anwendung ausführen kann. Das Modell kann als Antwort einen **Tool-Aufruf** anfordern, etwa für eine Berechnung oder eine Datenbankabfrage. In einem solchen Aufruf werden der Funktionsname und die benötigten Eingabewerte angegeben. Die Ausführung wird vom Anwendungscode übernommen. Dadurch kann aus einer Texteingabe wie `5 + 3` zuerst ein strukturierter Auftrag und dann ein berechnetes Ergebnis werden. [OpenRouter zu Tool Calling](https://openrouter.ai/docs/guides/features/tool-calling)

Jedes Werkzeug wird mit einem Namen, einer Beschreibung und einem Parameterschema definiert.

| Angabe | Aufgabe |
|---|---|
| `name` | Bezeichnet die Funktion, die angefordert werden kann. |
| `description` | Beschreibt die Aufgabe der Funktion und wann sie verwendet werden soll. |
| `parameters` | Legt die Namen und Typen der erwarteten Eingabewerte als JSON Schema fest. |

Das Wort **Parameter** bezeichnet hier einen Platzhalter wie `a`. Der konkrete Wert `5`, der beim Aufruf übergeben wird, ist ein **Argument**. Das Schema für einen Tool-Aufruf beschreibt die Eingabe einer Funktion. Beim Schema in [foundation.py](foundation.py) wird die Form der fertigen Modellantwort beschrieben.

## Ablauf in function_calling.py

In [function_calling.py](function_calling.py) werden zwei Python-Funktionen definiert. Mit `add_numbers(a, b)` wird `a + b` berechnet. Mit `multiply_numbers(a, b)` wird `a * b` berechnet. Danach werden beide Funktionen in der Liste `tools` beschrieben.

| Werkzeug | Vorgabe aus `description` | Beispieleingabe |
|---|---|---|
| `add_numbers` | Einzelner Ausdruck mit zwei Zahlen und `+` | `5 + 3` |
| `multiply_numbers` | Einzelner Ausdruck mit zwei Zahlen und `*` | `5 * 3` |

Für beide Werkzeuge werden `a` und `b` als Pflichtfelder vom Typ `number` beschrieben. Dadurch sind ganze Zahlen und Dezimalzahlen im Schema vorgesehen. Mit `additionalProperties: False` werden weitere Felder ausgeschlossen. Die Vorgabe, bei mehreren Ausdrücken auf einen Aufruf zu verzichten, wird in der Beschreibung an das Modell übermittelt. Die Auswahl des Werkzeugs wird anhand dieser Angaben vom Modell getroffen.

### 1. Eingabe und Werkzeuge an das Modell senden

In der Schleife wird eine Eingabe aus dem Terminal gelesen. Mit `exit` wird das Skript beendet. Für jede andere Eingabe wird eine eigenständige Anfrage mit der Systemanweisung, der aktuellen Benutzernachricht und `tools` an OpenRouter übermittelt. Der API-Schlüssel wird über `api_key_01` aus der `.env` geladen.

### 2. Die Modellantwort auswerten

Nach der Prüfung des HTTP-Status wird aus `choices[0]["message"]` die Modellnachricht gelesen. Mit `assistant_message.get("tool_calls", [])` wird die Liste der angeforderten Aufrufe geholt. Bei leerer Liste wird der Antworttext aus `content` ausgegeben.

```mermaid
flowchart TD
    Input["Eingabe: 5 + 3"] --> Request["Eingabe und Werkzeuge werden gesendet"]
    Request --> Reply{"Wurde ein Tool-Aufruf angefordert?"}
    Reply -->|Nein| Text["Antworttext wird ausgegeben"]
    Reply -->|Ja| Parse["Funktionsname und Argumente werden gelesen"]
    Parse --> Execute["add_numbers(5, 3) wird in Python ausgeführt"]
    Execute --> Display["Ergebnis 8 wird ausgegeben"]
```

Für `5 + 3` kann ein Eintrag in `tool_calls` in gekürzter Form so aussehen.

```json
{
  "function": {
    "name": "add_numbers",
    "arguments": "{\"a\": 5, \"b\": 3}"
  }
}
```

### 3. Die passende Funktion ausführen

Unter `call["function"]["name"]` steht der angeforderte Funktionsname. `arguments` enthält zunächst einen String mit JSON. Durch `json.loads()` wird daraus das Dictionary `params`. Über `params["a"]` und `params["b"]` werden die Werte `5` und `3` gelesen. Mit `if` und `elif` wird der Name einer der beiden definierten Funktionen zugeordnet. Für unbekannte Namen wird `Unknown function` mit dem Namen als Ergebnistext gesetzt.

Bei der Addition wird `8` in `result` gespeichert und als `Bot: (tool call: add_numbers)  8` ausgegeben. Werden mehrere Aufrufe geliefert, werden sie nacheinander verarbeitet. Die Ausgabe steht nach der Schleife, weshalb nur der letzte Name mit seinem Ergebnis erscheint.

Bei einem vollständigen Dialog mit Werkzeugen kann ein Ergebnis mit der Rolle `tool` und einer passenden `tool_call_id` an das Modell zurückgeschickt werden. Daraus kann dann eine Antwort in natürlicher Sprache erzeugt werden. Der Ablauf in dieser Datei endet mit der Ausgabe im Terminal. [OpenRouter zur Rückgabe von Werkzeugergebnissen](https://www.openrouter.ai/docs/guides/features/tool-calling)
