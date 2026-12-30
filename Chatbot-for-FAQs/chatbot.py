"""Chatbot for FAQs — CodeAlpha internship task.

The chatbot answers user questions from a collected FAQ dataset
(``faqs.json``). Each FAQ question and the user's question are
preprocessed (lowercasing, punctuation removal, tokenization,
stop-word removal and light stemming), converted into TF-IDF
vectors, and compared with cosine similarity. The answer of the
most similar FAQ is returned as the chatbot response.

NLP preprocessing uses NLTK when it is installed
(``pip install -r requirements.txt``) and falls back to a small
built-in tokenizer/stemmer otherwise, so the chatbot also runs
with the Python standard library alone.

Usage:
    python chatbot.py                  # interactive chat
    python chatbot.py --ask "How much do your services cost?"
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------------------
# Optional NLTK support (tokenization + Porter stemming)
# ---------------------------------------------------------------------------
try:
    from nltk.stem import PorterStemmer
    from nltk.tokenize import word_tokenize

    _stemmer = PorterStemmer()

    def _tokenize(text: str) -> list[str]:
        return word_tokenize(text)

    def _stem(word: str) -> str:
        return _stemmer.stem(word)

    NLP_BACKEND = "NLTK"
except Exception:  # NLTK not installed -> standard-library fallback
    def _tokenize(text: str) -> list[str]:
        return re.findall(r"[a-z0-9']+", text)

    def _stem(word: str) -> str:
        # Very light suffix stripping (services -> servic, booking -> book)
        for suffix in ("ing", "edly", "edly", "ies", "es", "ed", "ly", "s"):
            if len(word) > len(suffix) + 3 and word.endswith(suffix):
                word = word[: -len(suffix)]
                if suffix == "ies":
                    word += "y"
                break
        return word

    NLP_BACKEND = "built-in tokenizer (install NLTK for full NLP preprocessing)"

STOP_WORDS = {
    "a", "an", "the", "is", "are", "am", "was", "were", "be", "been",
    "do", "does", "did", "can", "could", "will", "would", "should",
    "i", "you", "he", "she", "it", "we", "they", "me", "my", "your",
    "what", "when", "where", "who", "why", "how", "which",
    "to", "of", "in", "on", "for", "with", "and", "or", "if", "at",
    "this", "that", "there", "here", "please", "tell", "about",
}

# Synonyms help intent matching when the user uses different words.
SYNONYMS = {
    "price": "cost", "pricing": "cost", "charge": "cost", "fee": "cost",
    "rates": "cost", "expensive": "cost",
    "phone": "contact", "call": "contact", "email": "contact",
    "reach": "contact", "number": "contact",
    "site": "website", "web": "website", "webpage": "website",
    "rank": "seo", "ranking": "seo", "google": "seo",
    "clients": "customer", "customers": "customer",
    "book": "booking", "reserve": "booking", "appointment": "booking",
    "located": "location", "address": "location", "based": "location",
    "fast": "long", "duration": "long",
}


def preprocess(text: str) -> list[str]:
    """Clean, tokenize, remove stop words, normalize and stem text."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s']", " ", text)
    tokens = []
    for token in _tokenize(text):
        token = token.strip("'")
        if not token or token in STOP_WORDS:
            continue
        token = SYNONYMS.get(token, token)
        tokens.append(_stem(token))
    return tokens


class FAQChatbot:
    """TF-IDF + cosine-similarity FAQ chatbot."""

    def __init__(self, faqs: list[dict], threshold: float = 0.18):
        self.faqs = faqs
        self.threshold = threshold
        self.documents = [preprocess(faq["question"]) for faq in faqs]
        self.idf = self._compute_idf(self.documents)
        self.vectors = [self._tfidf(doc) for doc in self.documents]

    @staticmethod
    def _compute_idf(documents: list[list[str]]) -> dict[str, float]:
        total = len(documents)
        doc_frequency: Counter[str] = Counter()
        for doc in documents:
            doc_frequency.update(set(doc))
        return {
            term: math.log((total + 1) / (count + 1)) + 1.0
            for term, count in doc_frequency.items()
        }

    def _tfidf(self, tokens: list[str]) -> dict[str, float]:
        if not tokens:
            return {}
        counts = Counter(tokens)
        vector = {
            term: (count / len(tokens)) * self.idf.get(term, 1.0)
            for term, count in counts.items()
        }
        norm = math.sqrt(sum(value * value for value in vector.values()))
        if norm:
            vector = {term: value / norm for term, value in vector.items()}
        return vector

    @staticmethod
    def _cosine(a: dict[str, float], b: dict[str, float]) -> float:
        if not a or not b:
            return 0.0
        smaller, larger = (a, b) if len(a) < len(b) else (b, a)
        return sum(value * larger.get(term, 0.0) for term, value in smaller.items())

    def ask(self, question: str) -> dict:
        """Return the best matching FAQ answer for a user question."""
        query_vector = self._tfidf(preprocess(question))
        best_index, best_score = -1, 0.0
        for index, vector in enumerate(self.vectors):
            score = self._cosine(query_vector, vector)
            if score > best_score:
                best_index, best_score = index, score

        if best_index == -1 or best_score < self.threshold:
            return {
                "answer": (
                    "Sorry, I could not find a matching answer. Please try "
                    "asking in different words, or contact Muhammad Sohail "
                    "at sohailautomation68@gmail.com / WhatsApp "
                    "+92 348 6622127."
                ),
                "matched_question": None,
                "confidence": round(best_score, 3),
            }

        faq = self.faqs[best_index]
        return {
            "answer": faq["answer"],
            "matched_question": faq["question"],
            "confidence": round(best_score, 3),
        }


def load_chatbot(path: Path | None = None) -> FAQChatbot:
    faq_path = path or Path(__file__).with_name("faqs.json")
    data = json.loads(faq_path.read_text(encoding="utf-8"))
    return FAQChatbot(data["faqs"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Chatbot for FAQs")
    parser.add_argument("--ask", help="Ask one question and exit")
    parser.add_argument("--faqs", type=Path, help="Path to a custom faqs.json")
    args = parser.parse_args(argv)

    chatbot = load_chatbot(args.faqs)

    if args.ask:
        result = chatbot.ask(args.ask)
        print(result["answer"])
        if result["matched_question"]:
            print(
                f"\n[Matched FAQ: {result['matched_question']} | "
                f"confidence: {result['confidence']}]"
            )
        return 0

    print("=" * 60)
    print("  Sohail AI — FAQ Chatbot")
    print(f"  NLP preprocessing: {NLP_BACKEND}")
    print("  Ask a question, or type 'quit' to exit.")
    print("=" * 60)
    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBot: Goodbye!")
            return 0
        if question.lower() in {"quit", "exit", "bye"}:
            print("Bot: Goodbye! Thank you for chatting.")
            return 0
        if question:
            print(f"Bot: {chatbot.ask(question)['answer']}")


if __name__ == "__main__":
    sys.exit(main())
