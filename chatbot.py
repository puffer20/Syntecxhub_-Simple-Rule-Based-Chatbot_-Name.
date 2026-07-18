"""Interactive, rule-based console chatbot with a small knowledge base."""

from __future__ import annotations

import json
import logging
import random
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional


BASE_DIR = Path(__file__).resolve().parent
KB_FILE = BASE_DIR / "knowledge_base.json"
LOG_DIR = BASE_DIR / "logs"


@dataclass
class Match:
    intent: str
    response: str


class RuleBasedChatbot:
    """A small chatbot that routes messages using regular-expression patterns."""

    RULES = {
        "greeting": {
            "patterns": [r"\b(hi|hello|hey|good morning|good afternoon|good evening)\b"],
            "responses": [
                "Hello! How can I help you today?",
                "Hi there! What would you like to know?",
            ],
        },
        "help": {
            "patterns": [r"\b(help|what can you do|commands|support)\b"],
            "responses": [
                "I can chat, answer questions from my knowledge base, and respond to /help, /history, and /quit.",
            ],
        },
        "how_are_you": {
            "patterns": [r"\bhow are you\b", r"\bhow('?s| is) it going\b"],
            "responses": ["I'm doing well, thanks for asking. How can I assist you?"],
        },
        "thanks": {
            "patterns": [r"\b(thanks|thank you|thx)\b"],
            "responses": ["You're welcome!", "Happy to help!"],
        },
        "goodbye": {
            "patterns": [r"\b(bye|goodbye|see you|exit|quit)\b"],
            "responses": ["Goodbye! Have a great day."],
        },
        "name": {
            "patterns": [r"\b(your name|who are you)\b"],
            "responses": ["I'm RuleBot, a simple rule-based chatbot."],
        },
    }

    def __init__(self, knowledge_base: dict[str, str]) -> None:
        self.knowledge_base = knowledge_base
        self.history: list[dict[str, str]] = []

    def find_intent(self, message: str) -> Optional[Match]:
        for intent, rule in self.RULES.items():
            if any(re.search(pattern, message, re.IGNORECASE) for pattern in rule["patterns"]):
                return Match(intent, random.choice(rule["responses"]))
        return None

    def search_knowledge_base(self, message: str) -> Optional[str]:
        """Return the best keyword-overlap match from the local knowledge base."""
        words = set(re.findall(r"[a-zA-Z0-9]+", message.lower()))
        words -= {"what", "is", "are", "the", "a", "an", "about", "tell", "me", "can", "you"}
        best_key, best_score = "", 0
        for key, answer in self.knowledge_base.items():
            candidate_words = set(re.findall(r"[a-zA-Z0-9]+", key.lower()))
            score = len(words & candidate_words)
            if score > best_score:
                best_key, best_score = key, score
        return self.knowledge_base[best_key] if best_score else None

    def reply(self, message: str) -> str:
        match = self.find_intent(message)
        answer = match.response if match else self.search_knowledge_base(message)
        if not answer:
            answer = "I'm not sure about that yet. Try /help or ask about Python, AI, or this project."
        self.history.append({"time": datetime.now().isoformat(timespec="seconds"), "user": message, "bot": answer})
        return answer


def load_knowledge_base() -> dict[str, str]:
    with KB_FILE.open(encoding="utf-8") as file:
        return json.load(file)


def configure_logging() -> logging.Logger:
    LOG_DIR.mkdir(exist_ok=True)
    log_file = LOG_DIR / f"conversation_{datetime.now():%Y%m%d_%H%M%S}.log"
    logging.basicConfig(filename=log_file, level=logging.INFO, format="%(asctime)s | %(message)s")
    return logging.getLogger("rulebot")


def print_history(history: list[dict[str, str]]) -> None:
    if not history:
        print("No messages yet.")
        return
    for entry in history:
        print(f"[{entry['time']}] You: {entry['user']}\nRuleBot: {entry['bot']}")


def main() -> None:
    bot = RuleBasedChatbot(load_knowledge_base())
    logger = configure_logging()
    print("RuleBot: Hello! Type /help for commands, /history to see this chat, or /quit to exit.")

    while True:
        try:
            message = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nRuleBot: Goodbye!")
            break
        if not message:
            continue
        if message.lower() == "/quit":
            print("RuleBot: Goodbye! Have a great day.")
            break
        if message.lower() == "/help":
            print("RuleBot: Ask a question, or use /history and /quit.")
            continue
        if message.lower() == "/history":
            print_history(bot.history)
            continue

        answer = bot.reply(message)
        logger.info("USER: %s | BOT: %s", message, answer)
        print(f"RuleBot: {answer}")


if __name__ == "__main__":
    main()
