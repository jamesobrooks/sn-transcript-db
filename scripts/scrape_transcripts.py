#!/usr/bin/env python3
"""Script to scrape all Security Now transcripts."""

import argparse
import logging

from sn_vector_db.config import Config
from sn_vector_db.scraper import Scraper


def get_last_downloaded() -> int:
    """Find the highest-numbered episode already downloaded."""
    if not Config.TRANSCRIPTS_DIR.exists():
        return 0
    max_episode = 0
    for f in Config.TRANSCRIPTS_DIR.glob("sn-*.txt"):
        try:
            episode = int(f.stem.split("-")[1])
            max_episode = max(max_episode, episode)
        except ValueError:
            continue
    return max_episode


def main():
    parser = argparse.ArgumentParser(description="Scrape Security Now transcripts")
    parser.add_argument(
        "--start", type=int, help="Start episode (default: last downloaded + 1)"
    )
    parser.add_argument("--end", type=int, help="End episode (default: auto-detect)")
    parser.add_argument(
        "--rate-limit", type=float, default=1.0, help="Seconds between requests"
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO)
    scraper = Scraper(rate_limit=args.rate_limit)

    last_downloaded = get_last_downloaded()
    start_episode = args.start if args.start else last_downloaded + 1
    end_episode = args.end or scraper.get_latest_episode()

    if start_episode > end_episode:
        print(
            f"No new episodes to scrape. Last: {last_downloaded}, Latest: {end_episode}"
        )
        return

    print(f"Scraping episodes {start_episode} to {end_episode}")

    count = 0
    for _episode, _text in scraper.fetch_all(start_episode, end_episode):
        count += 1
        if count % 50 == 0:
            print(f"Progress: {count} episodes downloaded")

    print(f"Done! Downloaded {count} transcripts.")
