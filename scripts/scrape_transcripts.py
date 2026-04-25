#!/usr/bin/env python3
"""Script to scrape all Security Now transcripts."""

import argparse
import logging
from sn_vector_db.scraper import Scraper


def main():
    parser = argparse.ArgumentParser(description="Scrape Security Now transcripts")
    parser.add_argument("--start", type=int, default=1, help="Start episode")
    parser.add_argument("--end", type=int, help="End episode (default: auto-detect)")
    parser.add_argument("--rate-limit", type=float, default=1.0, help="Seconds between requests")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO)
    scraper = Scraper(rate_limit=args.rate_limit)

    end_episode = args.end or scraper.get_latest_episode()
    print(f"Scraping episodes {args.start} to {end_episode}")

    count = 0
    for episode, text in scraper.fetch_all(args.start, end_episode):
        count += 1
        if count % 50 == 0:
            print(f"Progress: {count} episodes downloaded")

    print(f"Done! Downloaded {count} transcripts.")


if __name__ == "__main__":
    main()