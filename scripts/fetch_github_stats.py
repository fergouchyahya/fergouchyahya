"""Fetch public GitHub data using the signed-out calendar and GitHub CLI."""

import argparse
import json
import re
import subprocess
from collections import Counter
from datetime import UTC, date, datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen

import yaml

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

CONTRIBUTIONS_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      commitContributionsByRepository(maxRepositories: 100) {
        repository { visibility }
        contributions { totalCount }
      }
      pullRequestContributionsByRepository(maxRepositories: 100) {
        repository { visibility }
        contributions { totalCount }
      }
    }
  }
}
"""


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.counts = {}
        self.target = None
        self.label = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "data-date" in attrs:
            self.cells[attrs["id"]] = date.fromisoformat(attrs["data-date"]).isoformat()
        if tag == "tool-tip":
            self.target = attrs.get("for")
            self.label = []

    def handle_data(self, text):
        if self.target:
            self.label.append(text)

    def handle_endtag(self, tag):
        if tag == "tool-tip" and self.target:
            match = re.match(
                r"\s*(No|[0-9][0-9,]*) contributions? on\b", "".join(self.label)
            )
            if match:
                count = match[1]
                self.counts[self.target] = (
                    0 if count == "No" else int(count.replace(",", ""))
                )
            self.target = None


def parse_calendar(html):
    parser = CalendarParser()
    parser.feed(html)
    if not parser.cells or parser.cells.keys() - parser.counts.keys():
        raise ValueError(
            "GitHub calendar markup has missing dates or contribution counts"
        )
    return dict(
        sorted((day, parser.counts[cell]) for cell, day in parser.cells.items())
    )


def gh_json(*args):
    return json.loads(subprocess.check_output(["gh", "api", *args], text=True))


def public_calendar(login):
    # An unsigned request prevents the owner's private activity from entering the snapshot.
    with urlopen(
        f"https://github.com/users/{login}/contributions", timeout=30
    ) as response:
        days = parse_calendar(response.read().decode("utf-8"))
    dates = list(map(date.fromisoformat, days))
    today = datetime.now(UTC).date()
    if not 365 <= len(dates) <= 372 or (today - dates[-1]).days not in {0, 1}:
        raise ValueError("Unexpected range in the public GitHub calendar")
    if (dates[-1] - dates[0]).days + 1 != len(dates):
        raise ValueError("The public GitHub calendar has missing dates")
    start = (dates[-1] - timedelta(days=364)).isoformat()
    return {day: count for day, count in days.items() if day >= start}


def public_counts(login, days):
    first, last = next(iter(days)), next(reversed(days))
    result = gh_json(
        "graphql",
        "-f",
        f"query={CONTRIBUTIONS_QUERY}",
        "-f",
        f"login={login}",
        "-f",
        f"from={first}T00:00:00Z",
        "-f",
        f"to={last}T23:59:59Z",
    )
    groups = result["data"]["user"]["contributionsCollection"]
    totals = {}
    for name, key in (
        ("commits", "commitContributionsByRepository"),
        ("pull_requests", "pullRequestContributionsByRepository"),
    ):
        repos = groups[key]
        if len(repos) >= 100:
            raise ValueError(
                f"GitHub's repository group limit may have truncated {name}"
            )
        totals[name] = sum(
            repo["contributions"]["totalCount"]
            for repo in repos
            if repo["repository"]["visibility"] == "PUBLIC"
        )
    return totals


def repository_totals(login):
    lines = subprocess.check_output(
        [
            "gh",
            "api",
            f"users/{login}/repos?type=owner&per_page=100",
            "--paginate",
            "--jq",
            '.[] | select(.visibility == "public") | {full_name, fork, stargazers_count} | @json',
        ],
        text=True,
    )
    repos = [json.loads(line) for line in lines.splitlines()]
    languages = Counter()
    for repo in repos:
        if not repo["fork"]:
            languages.update(gh_json(f"repos/{repo['full_name']}/languages"))
    return {
        "repositories": len(repos),
        "stars": sum(repo["stargazers_count"] for repo in repos),
        "languages": dict(
            sorted(languages.items(), key=lambda pair: (-pair[1], pair[0]))
        ),
    }


def write_snapshot(filename, snapshot):
    path = ASSETS / filename
    temporary = path.with_suffix(".tmp")
    temporary.write_text(
        json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    temporary.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--stats-only", action="store_true")
    modes.add_argument("--calendar-only", action="store_true")
    args = parser.parse_args()
    login = yaml.safe_load((ROOT / "config/profile.yaml").read_text())["github"]
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", login):
        raise ValueError("Invalid GitHub username")
    days = public_calendar(login)
    if not args.calendar_only:
        totals = public_counts(login, days) | repository_totals(login)
        write_snapshot("github-stats.json", {**totals, "days": days})
    if not args.stats_only:
        write_snapshot("calendar.json", days)


if __name__ == "__main__":
    main()
