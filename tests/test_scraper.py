from unittest.mock import MagicMock

from sn_vector_db.config import Config
from sn_vector_db.scraper import Scraper


def _scraper_with_archive_html(html: str) -> Scraper:
    """Scraper whose HTTP GET returns the given HTML for the archive page."""
    scraper = Scraper()
    session = MagicMock()
    response = MagicMock()
    response.text = html
    response.raise_for_status.return_value = None
    session.get.return_value = response
    scraper.session = session
    return scraper


def test_get_latest_episode_from_transcript_links():
    html = (
        '<a href="/sn/sn-1082.txt">episode</a>'
        '<a href="/sn/sn-1095.txt">episode</a>'
        '<a href="/sn/sn-1088.txt">episode</a>'
    )
    scraper = _scraper_with_archive_html(html)
    assert scraper.get_latest_episode() == 1095


def test_get_latest_episode_handles_three_digit_episodes():
    html = (
        '<a href="/sn/sn-999.txt">episode</a>'
        '<a href="/sn/sn-1001.txt">episode</a>'
    )
    scraper = _scraper_with_archive_html(html)
    assert scraper.get_latest_episode() == 1001


def test_fetch_all_skips_known_missing_episodes_without_request(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(Config, "TRANSCRIPTS_DIR", tmp_path)
    scraper = Scraper()
    session = MagicMock()
    response = MagicMock()
    response.text = "episode text"
    response.raise_for_status.return_value = None
    session.get.return_value = response
    scraper.session = session

    episodes = [ep for ep, _ in scraper.fetch_all(start_episode=435, end_episode=437)]

    assert episodes == [435, 437]
    requested = [c.args[0] for c in session.get.call_args_list]
    assert all("436" not in url for url in requested)