import asyncio
from unittest.mock import MagicMock

import pytest

from scripts import mcp_server


@pytest.fixture(autouse=True)
def reset_query_singleton():
    """Isolate the module-level lazy TranscriptQuery singleton between tests."""
    mcp_server._query = None
    yield
    mcp_server._query = None


def test_search_transcripts_tool_registered():
    tools = asyncio.run(mcp_server.mcp.list_tools())
    assert [t.name for t in tools] == ["search_transcripts"]


def test_search_transcripts_returns_query_results(monkeypatch):
    results = [
        {"episode": 100, "score": 0.95, "text": "This is a test transcript."},
        {"episode": 50, "score": 0.8, "text": "Another result here."},
    ]
    mock_query = MagicMock()
    mock_query.return_value.search.return_value = results
    monkeypatch.setattr("sn_vector_db.query.TranscriptQuery", mock_query)

    output = mcp_server.search_transcripts("security now", limit=3)

    assert output == results


def test_search_transcripts_uses_default_limit(monkeypatch):
    results = [{"episode": 100, "score": 0.95, "text": "This is a test transcript."}]
    mock_query = MagicMock()

    def fake_search(query, limit):
        if limit != 5:
            return []
        return results

    mock_query.return_value.search.side_effect = fake_search
    monkeypatch.setattr("sn_vector_db.query.TranscriptQuery", mock_query)

    output = mcp_server.search_transcripts("security now")

    assert output == results


def test_search_transcripts_reuses_query_instance(monkeypatch):
    mock_query = MagicMock()
    monkeypatch.setattr("sn_vector_db.query.TranscriptQuery", mock_query)

    mcp_server.search_transcripts("first")
    mcp_server.search_transcripts("second")

    assert mock_query.call_count == 1
