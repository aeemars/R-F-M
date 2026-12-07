"""Unit tests for the pure Python FAQ search module."""

import pytest

from remote_faq_mcp.search import DEFAULT_LIMIT, MAX_LIMIT, load_faqs, normalize_query, search_faqs


def test_load_faqs_returns_expected_shape():
    faqs = load_faqs()
    assert len(faqs) == 10
    first = faqs[0]
    assert set(first.keys()) == {"id", "category", "question", "answer"}
    assert all(isinstance(first[k], str) and first[k] for k in first)


def test_normalize_query_lowercases_and_splits():
    assert normalize_query("  API   Key ") == ["api", "key"]


@pytest.mark.parametrize("bad_query", ["", "   ", "\t\n"])
def test_normalize_query_rejects_empty(bad_query: str):
    with pytest.raises(ValueError, match="empty"):
        normalize_query(bad_query)


def test_normalize_query_rejects_non_string():
    with pytest.raises(ValueError, match="string"):
        normalize_query(None)  # type: ignore[arg-type]


def test_search_faqs_case_insensitive_match():
    results = search_faqs("API KEY")
    ids = [item["id"] for item in results]
    assert "faq-01" in ids
    assert "faq-03" in ids


def test_search_faqs_matches_answer_text():
    results = search_faqs("HMAC-SHA256")
    assert [item["id"] for item in results] == ["faq-04"]


def test_search_faqs_orders_question_matches_first():
    # "dashboard" appears in answers of faq-01, faq-03, faq-05, and let's verify
    # a term that appears in both a question and an answer-only entry.
    sample = [
        {
            "id": "a1",
            "category": "general",
            "question": "Unrelated question",
            "answer": "Mentions webhook here.",
        },
        {
            "id": "q1",
            "category": "general",
            "question": "How do webhook retries work?",
            "answer": "Details inside.",
        },
    ]
    results = search_faqs("webhook", faqs=sample)
    assert [item["id"] for item in results] == ["q1", "a1"]


def test_search_faqs_no_matches_returns_empty_list():
    assert search_faqs("nonexistent-topic-xyz") == []


def test_search_faqs_respects_limit_and_max_bound():
    many = [
        {
            "id": f"faq-{i}",
            "category": "test",
            "question": f"Question {i} about billing",
            "answer": "Billing answer.",
        }
        for i in range(15)
    ]
    assert len(search_faqs("billing", faqs=many)) == DEFAULT_LIMIT
    assert len(search_faqs("billing", limit=2, faqs=many)) == 2
    assert len(search_faqs("billing", limit=100, faqs=many)) == MAX_LIMIT


@pytest.mark.parametrize("bad_limit", [0, -1, True])
def test_search_faqs_rejects_invalid_limit(bad_limit):
    with pytest.raises(ValueError, match="positive integer"):
        search_faqs("api", limit=bad_limit)
