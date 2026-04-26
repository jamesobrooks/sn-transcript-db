import logging

from sentence_transformers import SentenceTransformer

from .config import Config

logger = logging.getLogger(__name__)


class Embedder:
    """Generates embeddings for transcript chunks."""

    def __init__(self, model_name: str = Config.EMBEDDING_MODEL):
        logger.info(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.dimension = Config.EMBEDDING_DIMENSION

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a list of texts."""
        embeddings = self.model.encode(texts, show_progress_bar=True)
        return embeddings.tolist()

    def embed_single(self, text: str) -> list[float]:
        """Generate embedding for a single text."""
        return self.model.encode([text])[0].tolist()
