# KinsKI

Ein deterministischer Chatbot im Stil von Klaus Kinski, inspiriert vom [ELIZA](https://de.wikipedia.org/wiki/ELIZA)-System der 1960er Jahre. Kein LLM, kein Netzwerk-Modell — nur Pattern-Matching, Regex und pure Wut.

Ansprechbar als interaktives CLI oder als OpenAI-kompatibler API-Server.

## Quickstart

Voraussetzung: [uv](https://docs.astral.sh/uv/) und Python >= 3.14.

```bash
# CLI-Modus
uv run python kinski.py

# API-Server
uv run python server.py
```

## API

Der Server stellt einen OpenAI-kompatiblen `/v1/chat/completions`-Endpunkt bereit. Jeder Client, der die OpenAI-API unterstützt, funktioniert — einfach die `base_url` auf den KinsKI-Server zeigen.

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"kinski-1","messages":[{"role":"user","content":"Wer bist du?"}]}'
```

```json
{
  "id": "kinski-c71a3fdd4a51",
  "object": "chat.completion",
  "model": "kinski-1",
  "choices": [
    {
      "message": {
        "role": "assistant",
        "content": "Ich bin KLAUS KINSKI! Der größte Schauspieler aller Zeiten! Und du wagst es, das zu FRAGEN?!"
      },
      "finish_reason": "stop"
    }
  ]
}
```

### Endpunkte

| Methode | Pfad | Beschreibung |
|---------|------|-------------|
| `POST` | `/v1/chat/completions` | Chat Completion (OpenAI-kompatibel) |
| `GET` | `/v1/models` | Verfügbare Modelle |
| `GET` | `/docs` | Interaktive OpenAPI-Dokumentation (Swagger UI) |

### Python-Client (OpenAI SDK)

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="nicht-noetig")
response = client.chat.completions.create(
    model="kinski-1",
    messages=[{"role": "user", "content": "Erzähl mir von Herzog"}],
)
print(response.choices[0].message.content)
```

## Docker

```bash
docker build -t kinski .
docker run -p 8000:8000 kinski
```

## Funktionsweise

Der Chatbot verwendet **kein** neuronales Netz oder Sprachmodell. Stattdessen:

1. **Pattern-Matching** — Reguläre Ausdrücke erkennen Themen in der Benutzereingabe (Herzog, Film, Geld, Religion, Beleidigungen, ...)
2. **Round-Robin-Auswahl** — Pro erkanntem Muster wird deterministisch durch einen Pool handgeschriebener Antworten rotiert
3. **Fallback** — Wenn kein Muster greift, antwortet Kinski mit einer generischen Tirade

Erkannte Themen: Kinski selbst, Werner Herzog, Film/Kino, Religion/Jesus, Liebe, Geld, Musik, Essen/Trinken, Wetter, Beleidigungen, Hilfe, Danke, Ja/Nein und allgemeine Fragen.

## Projektstruktur

```
kinski.py    — Chatbot-Kern (ELIZA-Engine, Patterns, CLI)
server.py    — FastAPI-Server (OpenAI-kompatible API)
Dockerfile   — Container-Image (python:3.14-slim + uv)
```

## Entstehung

Dieses Projekt wurde in einer einzelnen Session mit [Claude Code](https://claude.com/claude-code) (Anthropics CLI für Claude) erstellt.

| | |
|---|---|
| **Modell** | Claude Opus 4.6 (`claude-opus-4-6`) |
| **Session-Dauer** | ~20 Minuten |
| **API-Zeit** | ~5 Minuten |
| **Token-Kosten** | ~$1.00 |
| **Generierter Code** | ~400 Zeilen |

Der gesamte Code — Chatbot-Logik, API-Server, Dockerfile und diese README — wurde von Claude geschrieben und vom Menschen reviewt bzw. gesteuert.

## Lizenz

[MIT](LICENSE) — Kinski hätte gesagt: *"Macht damit was ihr wollt! Ihr werdet es sowieso RUINIEREN!"*
