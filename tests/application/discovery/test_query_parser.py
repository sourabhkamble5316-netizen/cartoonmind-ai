"""Unit tests for DiscoveryQueryParser."""

import unittest

from cartoonmind.application.discovery.query_parser import DiscoveryQueryParser


class TestDiscoveryQueryParser(unittest.TestCase):
    """Natural-language discovery query parsing."""

    def setUp(self) -> None:
        self.parser = DiscoveryQueryParser()

    def test_top_15_with_1_4_million_views(self) -> None:
        dq = self.parser.parse(
            "top 15 cartoon videos with more than 1.4 million views"
        )
        self.assertEqual(dq.limit, 15)
        self.assertEqual(dq.min_views, 1_400_000)
        self.assertEqual(dq.sort_by, "views")
        self.assertIn("cartoon", dq.search_term.lower())

    def test_top_10_trending_cartoons(self) -> None:
        dq = self.parser.parse("top 10 trending cartoons")
        self.assertEqual(dq.limit, 10)
        self.assertEqual(dq.sort_by, "views")
        self.assertEqual(dq.filter_type, "trending")
        self.assertIn("cartoon", dq.search_term.lower())

    def test_top_tom_and_jerry_videos(self) -> None:
        dq = self.parser.parse("top Tom and Jerry videos")
        self.assertEqual(dq.limit, 10)
        self.assertEqual(dq.franchise, "Tom and Jerry")
        self.assertIn("tom and jerry", dq.search_term.lower())

    def test_popular_mickey_mouse_cartoons(self) -> None:
        dq = self.parser.parse("popular Mickey Mouse cartoons")
        self.assertEqual(dq.sort_by, "views")
        self.assertEqual(dq.filter_type, "popular")
        self.assertEqual(dq.franchise, "Mickey Mouse")
        self.assertIn("mickey mouse", dq.search_term.lower())

    def test_no_explicit_limit_defaults_to_10(self) -> None:
        dq = self.parser.parse("Mickey Mouse classic episodes")
        self.assertEqual(dq.limit, 10)

    def test_views_in_thousands(self) -> None:
        dq = self.parser.parse("best 5 videos with more than 500k views")
        self.assertEqual(dq.limit, 5)
        self.assertEqual(dq.min_views, 500_000)
        self.assertEqual(dq.sort_by, "views")

    def test_views_plain_number(self) -> None:
        dq = self.parser.parse("cartoons with more than 1000000 views")
        self.assertEqual(dq.min_views, 1_000_000)

    def test_malformed_normal_query(self) -> None:
        dq = self.parser.parse("   steamboat willie whistle   ")
        self.assertEqual(dq.search_term, "steamboat willie whistle")
        self.assertIsNone(dq.min_views)

    def test_empty_query_fallback(self) -> None:
        dq = self.parser.parse("")
        self.assertEqual(dq.search_term, "cartoon english")


if __name__ == "__main__":
    unittest.main()
