"""Render a dashboard from a public GitHub snapshot."""

from datetime import date

from .svg import calendar_cells, frame, heat_level, label, rect, svg


def language_shares(stats):
    languages = stats["languages"]
    total = sum(languages.values())
    if not total:
        return []
    shown = [(name, share / total) for name, share in list(languages.items())[:4]]
    if len(languages) > 4:
        shown.append(("Other", sum(list(languages.values())[4:]) / total))
    return shown


def metrics(stats):
    return [
        ("Contributions", sum(stats["days"].values())),
        ("Public commits", stats["commits"]),
        ("Public PRs", stats["pull_requests"]),
        ("Public repos", stats["repositories"]),
        ("Stars received", stats["stars"]),
    ]


def statistics(stats, xp):
    days = stats["days"]
    first, last = next(iter(days)), next(reversed(days))
    body = frame(441, "06", "Player statistics")
    for index, (name, count) in enumerate(metrics(stats)):
        x = 28 + 166 * index
        body += rect(x, 77, 154, 72, "panel")
        body += label(x + 10, 113, f"{count:,}", 31, "hot" if not index else "ink")
        body += label(x + 10, 137, name, 14, "dim")

    body += label(28, 175, "CONTRIBUTION HISTORY", 16, "violet")
    body += label(852, 175, f"{first} → {last}", 15, "dim", 'text-anchor="end"')
    for (x, y, count), day in zip(calendar_cells(days), days, strict=True):
        px = 41 + x * 15
        body += rect(px, 205 + y * 12, 12, 9, f"h{heat_level(count)}")
        stamp = date.fromisoformat(day)
        if stamp.day == 1:
            body += label(px, 198, stamp.strftime("%b"), 12, "dim")
    for index in range(5):
        body += rect(744 + index * 15, 292, 12, 9, f"h{index}")
    body += label(702, 301, "LESS", 12, "dim")
    body += label(851, 301, "MORE", 12, "dim", 'text-anchor="end"')

    body += '<path d="M28 315H852" class="line"/>'
    body += label(28, 341, "LANGUAGES / PUBLIC CODE BY BYTES", 15, "violet")
    shares = language_shares(stats)
    tones = ("hot", "violet", "dim", "h3", "h1")
    if not shares:
        body += label(28, 374, "No language bytes reported", 15, "dim")
    x = 28
    for index, (_, share) in enumerate(shares):
        width = round(824 * share, 2)
        body += rect(x, 352, width, 12, tones[index])
        x += width
    for index, (name, share) in enumerate(shares):
        x = 28 + 166 * index
        body += rect(x, 378, 8, 8, tones[index])
        body += label(x + 14, 387, f"{name} {share:.1%}", 13, "dim")

    if xp["enabled"]:
        points = sum(days.values())
        per_level = xp["contributions_per_level"]
        if type(per_level) is not int or per_level <= 0:
            raise ValueError("contributions_per_level must be a positive integer")
        rank, progress = divmod(points, per_level)
        body += label(28, 417, f"LV {rank + 1:02}   ·   {points:,} XP", 16, "hot")
        body += rect(570, 406, 282, 10, "panel")
        body += rect(570, 406, round(282 * progress / per_level, 2), 10, "hot")
        body += label(
            556,
            416,
            f"{progress}/{per_level} TO NEXT LEVEL",
            13,
            "dim",
            'text-anchor="end"',
        )
    return svg(
        441,
        "GitHub statistics with activity totals, history, languages and optional XP.",
        body,
    )
