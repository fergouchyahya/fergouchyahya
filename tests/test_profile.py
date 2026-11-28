import unittest
from itertools import pairwise
from unittest.mock import patch

from scripts.fetch_github_stats import parse_calendar, public_counts
from scripts.generate_arcade import snake_route


class ProfileTests(unittest.TestCase):
    def test_calendar_orders_cells_and_parses_tooltip_counts(self):
        html = """
        <td id="day-2" data-date="2026-11-28"></td>
        <td data-date="2026-11-27" id="day-1"></td>
        <tool-tip for="day-2">1 contribution on November 28th.</tool-tip>
        <tool-tip for="day-1">No contributions on November 27th.</tool-tip>
        """
        self.assertEqual(parse_calendar(html), {"2026-11-27": 0, "2026-11-28": 1})

    def test_calendar_rejects_missing_counts(self):
        with self.assertRaises(ValueError):
            parse_calendar('<td data-date="2026-11-28" id="missing"></td>')

    def test_commit_and_pr_counts_only_include_public_repositories(self):
        repos = [
            {
                "repository": {"visibility": "PUBLIC"},
                "contributions": {"totalCount": 2},
            },
            {
                "repository": {"visibility": "PRIVATE"},
                "contributions": {"totalCount": 50},
            },
            {
                "repository": {"visibility": "INTERNAL"},
                "contributions": {"totalCount": 50},
            },
        ]
        response = {
            "data": {
                "user": {
                    "contributionsCollection": {
                        "commitContributionsByRepository": repos,
                        "pullRequestContributionsByRepository": repos[1:],
                    }
                }
            }
        }
        with patch("scripts.fetch_github_stats.gh_json", return_value=response):
            self.assertEqual(
                public_counts("test-user", {"2026-11-28": 2}),
                {"commits": 2, "pull_requests": 0},
            )

    def test_snake_route_is_contiguous_and_covers_calendar(self):
        route = snake_route(53)
        self.assertEqual(len(set(route)), 53 * 7)
        self.assertTrue(
            all(abs(x - u) + abs(y - v) == 1 for (x, y), (u, v) in pairwise(route))
        )


if __name__ == "__main__":
    unittest.main()
