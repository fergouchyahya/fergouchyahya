"""Render branch progression and evidenced technologies."""

from .svg import frame, icon, label, pixel_icon, rect, svg

STAGES = ["Exploring", "Coursework", "Applied", "Repeated practice", "Deep practice"]


TECH_GLYPHS = {
    "SQL": ("01110", "10001", "11111", "10001", "01110"),
    "dbt": ("11011", "11011", "00100", "11011", "11011"),
    "Dagster": ("11000", "11100", "10110", "10011", "11111"),
    "PostgreSQL / PostGIS": ("11110", "10101", "11101", "00101", "00110"),
    "Python": ("01110", "01010", "11111", "01010", "01110"),
    "XGBoost": ("10001", "01010", "00100", "01110", "10001"),
    "Optuna": ("00100", "01010", "10101", "01010", "00100"),
    "Linux": ("00100", "01110", "01010", "01110", "11011"),
    "Docker": ("00100", "00110", "11110", "11111", "01110"),
    "Grid’5000": ("11011", "11011", "00100", "11011", "11011"),
    "EnOSlib": ("10001", "01010", "00100", "00100", "01110"),
    "Network monitoring": ("00100", "00100", "10101", "01010", "00000"),
    "Intrusion detection": ("01110", "10001", "10101", "10001", "01110"),
    "Java": ("00100", "01110", "00000", "11011", "01110"),
    "Node.js": ("01110", "11011", "10101", "11011", "01110"),
    "C": ("01111", "11000", "10000", "11000", "01111"),
    "GitHub Actions": ("00100", "01100", "10111", "01100", "00100"),
}


def skill_tree(branches):
    height = 94 + 68 * len(branches)
    body = frame(height, "04", "Skill tree")
    body += (
        '<path d="M68 93V'
        + str(112 + 68 * (len(branches) - 1))
        + '" class="line" stroke-width="2"/>'
    )
    body += rect(64, 81, 8, 8, "hot")
    for index, branch in enumerate(branches):
        y = 88 + index * 68
        stage = branch["stage"]
        completed = STAGES.index(stage) + 1
        tone = "violet" if completed >= 3 else "hot"
        body += f'<path d="M68 {y + 24}H106" class="line" stroke-width="2"/>'
        body += rect(64, y + 20, 8, 8, tone)
        body += rect(105, y, 730, 57, "panel")
        body += rect(105, y, 4, 57, tone)
        body += icon(branch["icon"], 124, y + 16, tone=tone)
        body += label(163, y + 23, branch["name"], 19)
        x = 163
        for technology in branch["technologies"]:
            glyph = TECH_GLYPHS.get(
                technology, ("00100", "01110", "11111", "01110", "00100")
            )
            body += pixel_icon(glyph, x, y + 35, 2, tone)
            body += label(x + 15, y + 45, technology, 14, "dim")
            x += 30 + round(8.5 * len(technology))
        body += label(
            815,
            y + 22,
            f"{completed}/5 · {stage.upper()}",
            13,
            tone,
            'text-anchor="end"',
        )
        for point in range(5):
            color = tone if point < completed else "bg"
            body += rect(739 + 16 * point, y + 34, 12, 8, color)
    return svg(
        height, "Skill tree with five branches, technologies and progression.", body
    )
