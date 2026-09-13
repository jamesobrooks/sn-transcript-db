import logging
from pathlib import Path

import faiss
import numpy as np

from .chunker import Chunk
from .config import Config

logger = logging.getLogger(__name__)


class VectorDB:
    """Interface to FAISS vector database."""

    def __init__(self, path: Path | None = None):
        self.data_dir = path or Config.DATA_DIR
        self.index_path = self.data_dir / "faiss_index.bin"
        self.metadata_path = self.data_dir / "faiss_metadata.npy"
        self.index = None
        self.metadata = None
        self._load()

    def _load(self):
        """Load FAISS index and metadata."""
        if self.index_path.exists():
            self.index = faiss.read_index(str(self.index_path))
            self.metadata = np.load(str(self.metadata_path), allow_pickle=True)
            logger.info(f"Loaded FAISS index with {self.index.ntotal} vectors")
        else:
            logger.warning("FAISS index not found. Run embed_transcripts.py first.")

    def add_chunks(self, chunks: list[Chunk], embeddings: list[list[float]], start_id: int = 0):
        """Add chunks and their embeddings to the database."""
        if self.index is None:
            dimension = len(embeddings[0])
            self.index = faiss.IndexFlatIP(dimension)

        embeddings_array = np.array(embeddings).astype(np.float32)
        faiss.normalize_L2(embeddings_array)
        self.index.add(embeddings_array)

        # Append metadata
        new_metadata = [
            {
                "episode": chunk.episode,
                "start_index": chunk.start_index,
                "end_index": chunk.end_index,
                "text": chunk.text,
            }
            for chunk in chunks
        ]
        if self.metadata is None:
            self.metadata = np.array(new_metadata, dtype=object)
        else:
            self.metadata = np.append(self.metadata, new_metadata)

        self._save()
        logger.info(f"Added {len(chunks)} chunks to FAISS index")

    def _save(self):
        """Save FAISS index and metadata."""
        faiss.write_index(self.index, str(self.index_path))
        np.save(self.metadata_path, self.metadata)

    def search(self, query_vector: list[float], limit: int = 5) -> list[dict]:
        """Search for similar chunks."""
        if self.index is None:
            return []

        query_array = np.array([query_vector]).astype(np.float32)
        faiss.normalize_L2(query_array)

        distances, indices = self.index.search(query_array, limit)

        results = []
        for i, idx in enumerate(indices[0]):
            if idx < 0:  # FAISS returns -1 for empty slots
                continue
            meta = self.metadata[idx]
            results.append({
                "text": meta["text"],
                "episode": meta["episode"],
                "score": float(distances[0][i]),
            })
        return results

    def clear(self):
        """Clear all data from the database."""
        if self.index_path.exists():
            self.index_path.unlink()
        if self.metadata_path.exists():
            self.metadata_path.unlink()
        self.index = None
        self.metadata = None

    def get_episodes(self) -> list[int]:
        """Get list of episode IDs already in the database."""
        if self.metadata is None:
            return []
        episodes = set()
        for meta in self.metadata:
            episodes.add(meta["episode"])
        return list(episodes)
