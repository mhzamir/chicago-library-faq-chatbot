"""Source-cited FAQ chatbot for Chicago-area libraries.

Retrieval approach: TF-IDF vectors + cosine similarity. The chatbot returns
the closest official FAQ entry and its source URL instead of inventing text.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "data" / "faqs.json"
COLLECTED_DATA = ROOT / "data" / "pages.json"

# Short names people actually type, mapped to the full library name.
ALIASES = {
    "cpl": "Chicago Public Library",
    "uic": "University of Illinois Chicago Library",
    "uchicago": "University of Chicago Library",
    "u of c": "University of Chicago Library",
    "northwestern": "Northwestern University Libraries",
    "depaul": "DePaul University Library",
    "loyola": "Loyola University Chicago Libraries",
    "dominican": "Dominican University Rebecca Crown Library",
    "chicago state": "Chicago State University Library",
    "csu": "Chicago State University Library",
    "neiu": "Northeastern Illinois University Library",
    "northeastern": "Northeastern Illinois University Library",
    "iit": "Illinois Institute of Technology Galvin Library",
    "galvin": "Illinois Institute of Technology Galvin Library",
    "illinois tech": "Illinois Institute of Technology Galvin Library",
    "roosevelt": "Roosevelt University Library",
    "columbia college": "Columbia College Chicago Library",
    "city colleges": "City Colleges of Chicago Libraries",
    "ccc": "City Colleges of Chicago Libraries",
    "north park": "North Park University Brandel Library",
    "brandel": "North Park University Brandel Library",
    "saint xavier": "Saint Xavier University Library",
    "st xavier": "Saint Xavier University Library",
    "sxu": "Saint Xavier University Library",
    "concordia": "Concordia University Chicago Library",
}


def load_entries(path: Path | None = None) -> list[dict]:
    """Load FAQ entries. Prefer collected pages if they exist."""
    chosen = path or (COLLECTED_DATA if COLLECTED_DATA.exists() else DEFAULT_DATA)
    with open(chosen, encoding="utf-8") as f:
        return json.load(f)


class LibraryFAQChatbot:
    def __init__(self, entries: list[dict]):
        if not entries:
            raise ValueError("No FAQ entries provided.")
        self.entries = entries
        corpus = [
            f"{e.get('library', '')} {e.get('topic', '')} "
            f"{e.get('question', '')} {e.get('answer', '')}"
            for e in entries
        ]
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(corpus)

    def ask(self, question: str, library: str | None = None, top_k: int = 3) -> list[dict]:
        """Return the top matching FAQ entries with confidence scores."""
        query_vec = self.vectorizer.transform([question])
        scores = cosine_similarity(query_vec, self.matrix)[0].astype(float)
        # If the question names a library (or its short name), boost that
        # library's entries so "study room at UIC" does not match another
        # library's study-room FAQ.
        lowered = f" {question.lower()} "
        named = {
            full_name
            for alias, full_name in ALIASES.items()
            if f" {alias} " in lowered or f" {alias}?" in lowered
        }
        if named and not library:
            for i, entry in enumerate(self.entries):
                if entry.get("library") in named:
                    scores[i] += 0.35
        ranked = sorted(range(len(self.entries)), key=lambda i: scores[i], reverse=True)

        results = []
        for i in ranked:
            entry = self.entries[i]
            if library and entry.get("library") != library:
                continue
            results.append({**entry, "confidence": round(float(scores[i]), 3)})
            if len(results) >= top_k:
                break
        return results

    def answer(self, question: str, library: str | None = None) -> str:
        results = self.ask(question, library=library, top_k=1)
        if not results or results[0]["confidence"] < 0.05:
            return (
                "I could not find a confident match in the library FAQs. "
                "Please check the library's website or ask a librarian."
            )
        best = results[0]
        return (
            f"{best['answer']}\n\n"
            f"Library: {best['library']}\n"
            f"Source: {best['source_url']}\n"
            f"Confidence: {best['confidence']}"
        )


def main() -> None:
    question = " ".join(sys.argv[1:]) or "How do I renew my books?"
    bot = LibraryFAQChatbot(load_entries())
    print(bot.answer(question))


if __name__ == "__main__":
    main()
