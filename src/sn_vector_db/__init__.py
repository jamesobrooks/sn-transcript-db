def __getattr__(name):
    if name == "Embedder":
        from .embedder import Embedder

        return Embedder
    if name == "VectorDB":
        from .db import VectorDB

        return VectorDB
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


from .chunker import Chunk, TranscriptChunker
from .config import Config
from .query import TranscriptQuery
from .scraper import Scraper

__all__ = [
    "Config",
    "TranscriptChunker",
    "Chunk",
    "TranscriptQuery",
    "Scraper",
    "Embedder",
    "VectorDB",
]
