import re
from dataclasses import dataclass

from .config import Config


@dataclass
class Chunk:
    """A chunk of text from a transcript."""

    text: str
    episode: int
    start_index: int
    end_index: int
    min_size: int = 0
    max_size: int = 0


class TranscriptChunker:
    """Chunks transcript text into manageable pieces for embedding."""

    def __init__(
        self,
        min_size: int = Config.CHUNK_MIN_SIZE,
        max_size: int = Config.CHUNK_MAX_SIZE,
        overlap: int = Config.CHUNK_OVERLAP,
    ):
        self.min_size = min_size
        self.max_size = max_size
        self.overlap = overlap

    def chunk(self, text: str, episode: int = 0) -> list[Chunk]:
        """Split text into chunks within size bounds, avoiding sentence breaks."""
        if not text or not text.strip():
            return []

        sentence_pattern = r"([.!?]+)"
        parts = re.split(sentence_pattern, text)

        sentences = []
        for i in range(0, len(parts) - 1, 2):
            sent = parts[i]
            sep = parts[i + 1] if i + 1 < len(parts) else ""
            sentences.append(sent + sep)
        if len(parts) % 2 == 1:
            sentences.append(parts[-1])

        chunks = []
        current_chunk = ""
        current_position = 0

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            if current_chunk and len(current_chunk) + len(sentence) > self.max_size:
                if len(current_chunk) >= self.min_size:
                    chunk_start = current_position
                    chunk_end = current_position + len(current_chunk.strip())
                    chunks.append(
                        Chunk(
                            text=current_chunk.strip(),
                            episode=episode,
                            start_index=chunk_start,
                            end_index=chunk_end,
                            min_size=self.min_size,
                            max_size=self.max_size,
                        )
                    )
                    current_position = chunk_end - self.overlap

                if self.overlap > 0 and current_chunk:
                    overlap_start = max(0, len(current_chunk) - self.overlap)
                    current_chunk = current_chunk[overlap_start:]
                else:
                    current_chunk = ""

            if current_chunk:
                current_chunk = (current_chunk + " " + sentence).strip()
            else:
                current_chunk = sentence

        if current_chunk and len(current_chunk) >= self.min_size:
            chunk_start = current_position
            chunk_end = current_position + len(current_chunk.strip())
            chunks.append(
                Chunk(
                    text=current_chunk.strip(),
                    episode=episode,
                    start_index=chunk_start,
                    end_index=chunk_end,
                    min_size=self.min_size,
                    max_size=self.max_size,
                )
            )

        return chunks
