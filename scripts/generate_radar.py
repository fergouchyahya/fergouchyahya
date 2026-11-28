"""Render YAML attribute levels as a radar and staggered rank bars."""

import math

from .svg import frame, label, rect, svg

STYLE = """
.rank-fill{transform-box:fill-box;transform-origin:left center;animation:rank .9s ease-out both;
animation-delay:var(--delay)}
@keyframes rank{from{transform:scaleX(.02)}to{transform:scaleX(1)}}
"""


def radar(attributes):
    if len(attributes) < 3 or any(
        type(level) is not int or not 0 <= level <= 5 for level in attributes.values()
    ):
        raise ValueError(
            "Radar requires at least three integer attribute levels from 0 to 5"
        )
    center = (188, 230)
    angles = [
        math.tau * index / len(attributes) - math.pi / 2
        for index in range(len(attributes))
    ]

    def point(angle, rank):
        radius = 22 * rank
        return (
            center[0] + radius * math.cos(angle),
            center[1] + radius * math.sin(angle),
        )

    def polygon(ranks, style):
        points = " ".join(
            f"{x:.1f},{y:.1f}"
            for angle, rank in zip(angles, ranks, strict=True)
            for x, y in [point(angle, rank)]
        )
        return f'<polygon points="{points}" {style}/>'

    height = max(395, 111 + 29 * len(attributes))
    body = frame(height, "03", "Character attributes")
    body += rect(27, 76, 322, height - 103, "panel")
    body += label(45, 105, "ATTRIBUTE MAP", 15, "violet")
    for level in range(1, 6):
        body += polygon([level] * len(angles), 'class="grid" fill="none"')
    for index, angle in enumerate(angles):
        x, y = point(angle, 5)
        lx, ly = point(angle, 6.1)
        body += f'<path d="M188 230L{x:.1f} {y:.1f}" class="grid"/>'
        body += label(
            round(lx),
            round(ly + 5),
            f"{index + 1:02}",
            15,
            "dim",
            'text-anchor="middle"',
        )
    body += polygon(attributes.values(), 'class="area hotstroke" stroke-width="2"')
    for angle, level in zip(angles, attributes.values(), strict=True):
        x, y = point(angle, level)
        body += rect(round(x) - 3, round(y) - 3, 6, 6, "hot")

    body += label(374, 93, "DRAFT ASSESSMENT / 0–5", 15, "violet")
    for index, (name, level) in enumerate(attributes.items()):
        y = 121 + index * 29
        body += label(374, y + 12, f"{index + 1:02}", 15, "dim")
        body += label(409, y + 13, name, 17)
        for step in range(5):
            body += rect(663 + step * 24, y, 20, 14, "panel")
        body += f'<g class="rank-fill" style="--delay:{index * 45}ms">'
        for step in range(level):
            body += rect(663 + step * 24, y, 20, 14, "hot" if level >= 4 else "violet")
        body += "</g>" + label(795, y + 13, f"{level}/5", 16, "dim")
    return svg(
        height,
        "Character attributes, subjective draft ratings from zero to five.",
        body,
        style=STYLE,
    )
