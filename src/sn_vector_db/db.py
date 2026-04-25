import logging
from pathlib import Path
from typing import List, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from .config import Config
from .chunker import Chunk


logger = logging.getLogger(__name__)


class VectorDB:
    """Interface to Qdrant vector database."""

    def __init__(self, path: Optional[Path] = None):
        self.path = path or Config.QDRANT_DIR
        self.client = QdrantClient(path=str(self.path))
        self._ensure_collection()

    def _ensure_collection(self):
        """Create collection if it doesn't exist."""
        collections = self.client.get_collections().collections
        if Config.COLLECTION_NAME not in [c.name for c in collections]:
            self.client.create_collection(
                collection_name=Config.COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=Config.EMBEDDING_DIMENSION,
                    distance=Distance.COSINE,
                ),
            )
            logger.info(f"Created collection: {Config.COLLECTION_NAME}")

    def add_chunks(self, chunks: List[Chunk], embeddings: List[List[float]]):
        """Add chunks and their embeddings to the database."""
        points = [
            PointStruct(
                id=i,
                vector=embed,
                payload={
                    "text": chunk.text,
                    "episode": chunk.episode,
                    "start_index": chunk.start_index,
                    "end_index": chunk.end_index,
                },
            )
            for i, (chunk, embed) in enumerate(zip(chunks, embeddings))
        ]
        self.client.upsert(
            collection_name=Config.COLLECTION_NAME,
            points=points,
        )
        logger.info(f"Added {len(points)} chunks to database")

    def search(self, query_vector: List[float], limit: int = 5) -> List[dict]:
        """Search for similar chunks."""
        results = self.client.search(
            collection_name=Config.COLLECTION_NAME,
            query_vector=query_vector,
            limit=limit,
        )
        return [
            {
                "text": r.payload["text"],
                "episode": r.payload["episode"],
                "score": r.score,
            }
            for r in results
        ]

    def clear(self):
        """Clear all data from the collection."""
        self.client.delete_collection(Config.COLLECTION_NAME)
        self._ensure_collection()