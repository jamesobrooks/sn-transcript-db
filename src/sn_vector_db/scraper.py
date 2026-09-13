import logging
import time
from collections.abc import Iterator

import requests

from .config import Config

logger = logging.getLogger(__name__)

# Episodes where GRC never published a transcript (confirmed 404).
# Skipping these avoids needless requests on every scrape run.
MISSING_EPISODES = frozenset(
    {436, 487, 540, 592, 643, 695, 747, 798, 851, 903, 954, 1006, 1058, 1068, 1090}
)


class Scraper:
    """Scrapes Security Now transcripts from GRC."""

    def __init__(self, rate_limit: float = 1.0):
        self.rate_limit = rate_limit
        self.session = requests.Session()
        self.session.headers.update(
            {"User-Agent": "Security-Now-Vector-DB/1.0 (research purposes)"}
        )

    def get_transcript_url(self, episode: int) -> str:
        """Generate the URL for a given episode number."""
        if episode < 1000:
            return f"https://www.grc.com/sn/sn-{episode:03d}.txt"
        return f"https://www.grc.com/sn/sn-{episode}.txt"

    def fetch_transcript(self, episode: int) -> str | None:
        """Fetch a single transcript by episode number."""
        url = self.get_transcript_url(episode)
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.warning(f"Failed to fetch episode {episode}: {e}")
            return None

    def fetch_all(
        self, start_episode: int = 1, end_episode: int = 1075
    ) -> Iterator[tuple[int, str]]:
        """Fetch transcripts for a range of episodes."""
        Config.ensure_dirs()

        for episode in range(start_episode, end_episode + 1):
            if episode in MISSING_EPISODES:
                logger.info(f"Episode {episode} has no transcript on GRC, skipping")
                continue

            transcript_file = Config.TRANSCRIPTS_DIR / f"sn-{episode:04d}.txt"
            if transcript_file.exists():
                logger.info(f"Episode {episode} already exists, skipping")
                with open(transcript_file) as f:
                    yield episode, f.read()
                continue

            text = self.fetch_transcript(episode)
            if text:
                with open(transcript_file, "w") as f:
                    f.write(text)
                logger.info(f"Downloaded episode {episode}")
                yield episode, text
            else:
                logger.warning(f"No transcript for episode {episode}")

            time.sleep(self.rate_limit)

    def get_latest_episode(self) -> int:
        """Check the main page to find the latest episode number."""
        try:
            response = self.session.get(
                Config.GRC_BASE_URL + "/securitynow.htm", timeout=30
            )
            response.raise_for_status()
            import re

            episodes = re.findall(r"sn-(\d{3,4})\.txt", response.text)
            if episodes:
                return max(int(e) for e in episodes)
        except requests.RequestException as e:
            logger.warning(f"Failed to determine latest episode: {e}")
        return 1075
