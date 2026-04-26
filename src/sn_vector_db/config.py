from pathlib import Path


class Config:
    """Configuration for the Security Now vector database."""

    BASE_DIR = Path(__file__).parent.parent.parent
    DATA_DIR = BASE_DIR / "data"
    TRANSCRIPTS_DIR = DATA_DIR / "transcripts"
    QDRANT_DIR = DATA_DIR / "qdrant"

    GRC_BASE_URL = "https://www.grc.com"
    TRANSCRIPT_URL_TEMPLATE = GRC_BASE_URL + "/sn/sn-{episode:03d}.txt"

    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION = 384

    CHUNK_MIN_SIZE = 300
    CHUNK_MAX_SIZE = 600
    CHUNK_OVERLAP = 100

    COLLECTION_NAME = "security-now"

    @classmethod
    def ensure_dirs(cls):
        """Ensure required directories exist."""
        cls.TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
        cls.QDRANT_DIR.mkdir(parents=True, exist_ok=True)
