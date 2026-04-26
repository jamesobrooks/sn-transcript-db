

class TranscriptQuery:
    """Query interface for searching transcripts."""

    def __init__(self):
        from .db import VectorDB
        from .embedder import Embedder

        self.embedder = Embedder()
        self.db = VectorDB()

    def search(self, query: str, limit: int = 5) -> list[dict]:
        """Search transcripts for semantic similarity to query."""
        query_embedding = self.embedder.embed_single(query)
        return self.db.search(query_embedding, limit=limit)

    def format_results(self, results: list[dict]) -> str:
        """Format search results as a readable string."""
        output = []
        for i, r in enumerate(results, 1):
            output.append(
                f"[{i}] Episode {r['episode']} (score: {r['score']:.3f})\n"
                f"{r['text'][:300]}...\n"
            )
        return "\n".join(output)
