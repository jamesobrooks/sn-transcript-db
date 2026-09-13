"""MCP stdio server exposing Security Now transcript search as a tool."""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("sn-transcript-search")

_query = None


def _get_query():
    global _query
    if _query is None:
        from sn_vector_db.query import TranscriptQuery

        _query = TranscriptQuery()
    return _query


@mcp.tool()
def search_transcripts(query: str, limit: int = 5) -> list[dict]:
    """Search Security Now transcripts for semantic similarity to query."""
    return _get_query().search(query, limit=limit)


if __name__ == "__main__":
    mcp.run()
