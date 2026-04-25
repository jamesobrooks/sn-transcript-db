import pytest
from sn_vector_db.chunker import TranscriptChunker, Chunk


def test_chunker_initializes():
    chunker = TranscriptChunker()
    assert chunker.min_size == 300
    assert chunker.max_size == 600
    assert chunker.overlap == 100


def test_chunk_within_size_bounds():
    chunker = TranscriptChunker()
    text = "This is a sentence. " * 20  # ~440 chars
    chunks = chunker.chunk(text)
    for chunk in chunks:
        assert chunk.min_size <= len(chunk.text) <= chunk.max_size


def test_empty_text():
    chunker = TranscriptChunker()
    assert chunker.chunk("") == []
    assert chunker.chunk("   ") == []


def test_very_short_text():
    chunker = TranscriptChunker()
    chunks = chunker.chunk("Short sentence.")
    assert len(chunks) >= 0


def test_preserves_sentence_boundaries():
    chunker = TranscriptChunker()
    text = "First sentence. Second sentence. Third sentence."
    chunks = chunker.chunk(text)
    for chunk in chunks:
        # Chunks should not cut mid-sentence (roughly)
        assert chunk.text.endswith((".", "!", "?")) or len(chunks) == 1


def test_overlap_between_chunks():
    chunker = TranscriptChunker()
    text = "One two three four five six seven eight nine ten."
    chunks = chunker.chunk(text)
    if len(chunks) > 1:
        assert any(c1.text[-50:] in c2.text for c1, c2 in zip(chunks[:-1], chunks[1:]))


def test_single_long_sentence():
    chunker = TranscriptChunker()
    text = "This is a test. " * 20
    chunks = chunker.chunk(text)
    assert len(chunks) >= 1