# Security Now Transcript Vector Database

A local vector database of Security Now podcast transcripts for semantic search by coding agents.

## Overview

This project scrapes transcripts from GRC's Security Now podcast and embeds them into a local FAISS vector database for semantic search. Coding agents can query the database to find relevant information from the podcast episodes.

## Installation

This project uses `uv` for package management (see [AGENTS.md](./AGENTS.md) for why).

```bash
# Clone and setup
uv sync

# Install dev dependencies
uv sync --dev
```

## Usage

### Scrape Transcripts

```bash
# Scrape episodes 1-1075
python scripts/scrape_transcripts.py --start 1 --end 1075

# Or a smaller range
python scripts/scrape_transcripts.py --start 1 --end 10
```

### Embed Transcripts

```bash
# Embed all scraped transcripts (first time)
python scripts/embed_transcripts.py --rebuild

# Subsequent runs skip already-embedded episodes automatically
python scripts/embed_transcripts.py
```

### Export to FAISS (for faster search)

```bash
# Export Qdrant embeddings to FAISS format (one-time)
python scripts/export_to_faiss.py --rebuild
```

### Query

```python
from sn_vector_db.query import TranscriptQuery

q = TranscriptQuery()
results = q.search("your search query")
print(q.format_results(results))
```

## Development

### Run Tests

```bash
pytest tests/
```

### Lint

```bash
ruff check src/ tests/
```

### Format

```bash
ruff format src/ tests/
```

## Resources

- [Security Now Podcast](https://www.grc.com/securitynow.htm)
- [GRC Transcripts](https://www.grc.com/sn/sn-001.txt)