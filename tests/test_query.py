import pytest
from sn_vector_db.query import TranscriptQuery


def test_format_results():
    q = TranscriptQuery()
    results = [
        {"episode": 100, "score": 0.95, "text": "This is a test transcript."},
        {"episode": 50, "score": 0.8, "text": "Another result here."},
    ]
    formatted = q.format_results(results)
    assert "Episode 100" in formatted
    assert "score: 0.950" in formatted