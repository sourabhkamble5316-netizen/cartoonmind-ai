"""Unit tests for YouTube discovery search filtering (no live YouTube)."""

import unittest

from cartoonmind.application.discovery.query_parser import DiscoveryQueryParser
from cartoonmind.infrastructure.ingestion.youtube_discovery_service import (
    YouTubeDiscoveryService,
)


def _entry(v_id: str, views: int, title: str = "Cartoon") -> dict:
    return {
        "id": v_id,
        "title": title,
        "uploader": "Test Channel",
        "view_count": views,
        "duration": 120,
    }


class TestYouTubeDiscoverySearchHelpers(unittest.TestCase):
    """filter_rank_and_limit and search text helpers."""

    def test_resolve_yt_search_text_uses_franchise(self) -> None:
        parser = DiscoveryQueryParser()
        dq = parser.parse("top Tom and Jerry videos")
        text = YouTubeDiscoveryService.resolve_yt_search_text(dq)
        self.assertIn("Tom and Jerry", text)

    def test_compute_fetch_pool_oversamples_for_min_views(self) -> None:
        parser = DiscoveryQueryParser()
        dq = parser.parse("top 15 cartoon videos with more than 1.4 million views")
        pool = YouTubeDiscoveryService.compute_fetch_pool_size(dq, 15)
        self.assertGreaterEqual(pool, 40)
        self.assertLessEqual(pool, 60)

    def test_compute_fetch_pool_default_without_filters(self) -> None:
        parser = DiscoveryQueryParser()
        dq = parser.parse("steamboat willie")
        pool = YouTubeDiscoveryService.compute_fetch_pool_size(dq, 10)
        self.assertEqual(pool, 10)

    def test_filter_min_views_and_limit(self) -> None:
        parser = DiscoveryQueryParser()
        dq = parser.parse("top 15 cartoon videos with more than 1.4 million views")
        entries = [
            _entry("a", 2_000_000),
            _entry("b", 500_000),
            _entry("c", 1_500_000),
            _entry("d", 800_000),
        ]
        results = YouTubeDiscoveryService.filter_rank_and_limit(entries, dq, 15)
        self.assertEqual(len(results), 2)
        self.assertEqual({r["video_id"] for r in results}, {"a", "c"})

    def test_sort_by_views_descending(self) -> None:
        parser = DiscoveryQueryParser()
        dq = parser.parse("top 10 trending cartoons")
        entries = [
            _entry("low", 100_000),
            _entry("high", 5_000_000),
            _entry("mid", 1_000_000),
        ]
        results = YouTubeDiscoveryService.filter_rank_and_limit(entries, dq, 10)
        self.assertEqual([r["video_id"] for r in results], ["high", "mid", "low"])

    def test_returns_fewer_than_limit_when_not_enough_qualify(self) -> None:
        parser = DiscoveryQueryParser()
        dq = parser.parse("top 15 cartoon videos with more than 1.4 million views")
        entries = [_entry("only", 2_000_000)]
        results = YouTubeDiscoveryService.filter_rank_and_limit(entries, dq, 15)
        self.assertEqual(len(results), 1)
        self.assertFalse(any(r["views"] < 1_400_000 for r in results))


if __name__ == "__main__":
    unittest.main()
