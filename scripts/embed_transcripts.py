#!/usr/bin/env python3
"""Script to embed all transcripts into the vector database."""

import argparse
import logging
from pathlib import Path
from sn_vector_db.config import Config
from sn_vector_db.chunker import TranscriptChunker
from sn_vector_db.embedder import Embedder
from sn_vector_db.db import VectorDB


def main():
    parser = argparse.ArgumentParser(description="Embed Security Now transcripts")
    parser.add_argument("--rebuild", action="store_true", help="Clear and rebuild database")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO)
    Config.ensure_dirs()

    # Initialize components
    chunker = TranscriptChunker()
    embedder = Embedder()
    db = VectorDB()

    if args.rebuild:
        print("Clearing existing database...")
        db.clear()

    # Get existing episode IDs to skip
    existing_episodes = set(db.get_episodes())

    # Process all transcript files
    transcript_files = sorted(Config.TRANSCRIPTS_DIR.glob("sn-*.txt"))
    print(f"Found {len(transcript_files)} transcript files")

    total_chunks = 0
    current_id = 0
    for tf in transcript_files:
        episode = int(tf.stem.split("-")[1])
        
        if episode in existing_episodes:
            # print(f"Episode {episode}: already embedded, skipping")
            continue
        
        with open(tf) as f:
            text = f.read()

        chunks = chunker.chunk(text, episode=episode)
        if not chunks:
            continue

        texts = [c.text for c in chunks]
        embeddings = embedder.embed(texts)
        db.add_chunks(chunks, embeddings, start_id=current_id)
        
        total_chunks += len(chunks)
        current_id += len(chunks)
        print(f"Episode {episode}: {len(chunks)} chunks")

    print(f"Done! Embedded {total_chunks} total chunks")


if __name__ == "__main__":
    main()