# Simple Rule-Based Chatbot

A console chatbot built with Python pattern matching. It supports greetings, help and small-talk intents, answers from a small local knowledge base, and writes each conversation to `logs/`.

## Run

Use Python 3.10 or newer:

```powershell
python chatbot.py
```

Commands: `/help`, `/history`, and `/quit`.

## Customize

Add domain questions and answers to `knowledge_base.json`. Add conversational intents by extending `RULES` in `chatbot.py`.

LangChain is intentionally not used: this is a deterministic rule-based project, and the standard library is sufficient with no API key or package installation required.
