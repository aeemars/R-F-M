"""Plain Python FAQ dataset loader and keyword search."""

from __future__ import annotations

import json
from pathlib import Path
from typing import TypedDict

DEFAULT_FAQ_PATH = Path(__file__).resolve().parents[2] / "data" / "faq.json"
DEFAULT_LIMIT = 5
MAX_LIMIT = 10


class FAQEntry(TypedDict):
    """Single FAQ record loaded from the JSON dataset."""

    id: str
    category: str
    question: str
    answer: str


def load_faqs(path: Path | None = None) -> list[FAQEntry]:
    """Load and validate FAQ records from a JSON file."""
    target = path or DEFAULT_FAQ_PATH
    raw = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("FAQ dataset must be a JSON array.")

    entries: list[FAQEntry] = []
    required_keys = ("id", "category", "question", "answer")
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError("Each FAQ entry must be a JSON object.")
        if not all(isinstance(item.get(key), str) for key in required_keys):
            raise ValueError("Each FAQ entry must have string id, category, question, and answer.")
        entries.append(
            {
                "id": item["id"],
                "category": item["category"],
                "question": item["question"],
                "answer": item["answer"],
            }
        )
    return entries


def normalize_query(query: str) -> list[str]:
    """Validate and normalize a search query into lowercase keyword terms."""
    if not isinstance(query, str):
        raise ValueError("Query must be a string.")
    cleaned = query.strip().lower()
    if not cleaned:
        raise ValueError("Query must not be empty.")
    return cleaned.split()


def search_faqs(
    query: str,
    *,
    limit: int = DEFAULT_LIMIT,
    faqs: list[FAQEntry] | None = None,
) -> list[FAQEntry]:
    """Return bounded FAQ entries matching all query terms case-insensitively.

    Matching checks whether every whitespace-separated term in the normalized
    query appears in either the question or answer text. Question matches are
    ordered before answer-only matches. This is literal keyword matching, not
    semantic search.
    """
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("Limit must be a positive integer.")

    terms = normalize_query(query)
    bounded_limit = min(limit, MAX_LIMIT)
    dataset = faqs if faqs is not None else load_faqs()

    question_matches: list[FAQEntry] = []
    answer_only_matches: list[FAQEntry] = []

    for entry in dataset:
        question_text = entry["question"].lower()
        combined_text = f"{question_text} {entry['answer'].lower()}"

        if not all(term in combined_text for term in terms):
            continue

        if all(term in question_text for term in terms):
            question_matches.append(entry)
        else:
            answer_only_matches.append(entry)

    return (question_matches + answer_only_matches)[:bounded_limit]
