import pytest
from unittest.mock import Mock, patch
from sn_vector_db.query import TranscriptQuery


def test_format_results():
    with patch("sn_vector_db.query.Embedder"), patch("sn_vector_db.query.VectorDB"):
        q = TranscriptQuery()
        results = [
            {"episode": 100, "score": 0.95, "text": "This is a test transcript."},
            {"episode": 50, "score": 0.8, "text": "Another result here."},
        ]
        formatted = q.format_results(results)
        assert "Episode 100" in formatted
        assert "score: 0.950" in formatted