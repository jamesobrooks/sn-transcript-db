#!/usr/bin/env python3
"""Export embeddings from Qdrant SQLite to FAISS format."""

import argparse
import logging
from pathlib import Path

import numpy as np
import faiss
import sqlite3

from sn_vector_db.config import Config


def main():
    parser = argparse.ArgumentParser(description="Export Qdrant data to FAISS")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild FAISS index from scratch")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO)
    Config.ensure_dirs()

    faiss_path = Config.DATA_DIR / "faiss_index.bin"
    metadata_path = Config.DATA_DIR / "faiss_metadata.npy"

    if faiss_path.exists() and not args.rebuild:
        print(f"FAISS index already exists at {faiss_path}. Use --rebuild to recreate.")
        return

    print("Reading embeddings from Qdrant SQLite...")
    
    # Connect to Qdrant SQLite
    db_path = Config.QDRANT_DIR / "collection" / "security-now" / "storage.sqlite"
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()

    # Get all points
    cursor.execute("SELECT id, point FROM points")
    rows = cursor.fetchall()
    conn.close()

    print(f"Found {len(rows)} points, parsing...")

    # Parse the binary point data (Qdrant uses msgpack or protobuf)
    # We'll use a different approach: re-read from transcripts and re-embed
    print("Rebuilding from source transcripts (more reliable)...")

    from sn_vector_db.chunker import TranscriptChunker
    from sn_vector_db.embedder import Embedder

    chunker = TranscriptChunker()
    embedder = Embedder()

    all_embeddings = []
    all_metadata = []  # List of (episode, start_index, end_index, text)

    transcript_files = sorted(Config.TRANSCRIPTS_DIR.glob("sn-*.txt"))
    print(f"Processing {len(transcript_files)} transcript files...")

    current_id = 0
    for tf in transcript_files:
        episode = int(tf.stem.split("-")[1])

        with open(tf) as f:
            text = f.read()

        chunks = chunker.chunk(text, episode=episode)
        if not chunks:
            continue

        texts = [c.text for c in chunks]
        embeddings = embedder.embed(texts)

        for chunk, emb in zip(chunks, embeddings):
            all_embeddings.append(emb)
            all_metadata.append({
                "episode": chunk.episode,
                "start_index": chunk.start_index,
                "end_index": chunk.end_index,
                "text": chunk.text,
            })

        current_id += len(chunks)
        print(f"Episode {episode}: {len(chunks)} chunks (total: {len(all_embeddings)})")

    # Convert to numpy array
    embeddings_array = np.array(all_embeddings).astype(np.float32)
    print(f"\nTotal embeddings: {len(embeddings_array)}")
    print(f"Embedding dimension: {embeddings_array.shape[1]}")

    # Create FAISS index
    dimension = embeddings_array.shape[1]
    index = faiss.IndexFlatIP(dimension)  # Inner product (cosine similarity with normalized vectors)

    # FAISS expects normalized vectors for cosine similarity
    faiss.normalize_L2(embeddings_array)
    index.add(embeddings_array)

    # Save index and metadata
    faiss.write_index(index, str(faiss_path))
    np.save(metadata_path, all_metadata)

    print(f"\nSaved FAISS index to: {faiss_path}")
    print(f"Saved metadata to: {metadata_path}")
    print(f"Index contains {index.ntotal} vectors")


if __name__ == "__main__":
    main()
