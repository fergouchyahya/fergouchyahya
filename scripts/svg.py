"""Shared presentation for the terminal cards."""

from datetime import date
from html import escape

WIDTH = 880
CSS = """
.bg{fill:#14111b}.panel{fill:#211b2c}.line{stroke:#594761}.grid{stroke:#4b3c56}
.ink{fill:#f8ecdd}.dim{fill:#c8b5cb}.hot{fill:#ff859b}.violet{fill:#c6a9ee}
.h0{fill:#282130}.h1{fill:#603d68}.h2{fill:#945580}.h3{fill:#cb697f}.h4{fill:#ffa1a7}
.hotstroke{stroke:#ff859b}.violetstroke{stroke:#c6a9ee}.area{fill:#9a67b8;fill-opacity:.33}
text{font-family:'DejaVu Sans Mono',Consolas,monospace}
@media(prefers-color-scheme:light){
.bg{fill:#f8efe7}.panel{fill:#efe1e8}.line{stroke:#ad8fae}.grid{stroke:#b59fba}
.ink{fill:#271830}.dim{fill:#58415d}.hot{fill:#a32449}.violet{fill:#683c83}
.h0{fill:#eadfe8}.h1{fill:#c3a5d0}.h2{fill:#a477b3}.h3{fill:#a44473}.h4{fill:#a0264d}
.hotstroke{stroke:#a32449}.violetstroke{stroke:#683c83}.area{fill:#a66db9;fill-opacity:.25}
}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
"""

ICONS = {
    "database": ["01110", "11011", "10001", "11111", "01110"],
    "model": ["10001", "01010", "00100", "01010", "10001"],
    "server": ["11111", "11001", "11111", "11001", "11111"],
    "shield": ["11111", "10101", "10101", "01010", "00100"],
    "code": ["01010", "10001", "10101", "10001", "01010"],
    "compass": ["00100", "01110", "11011", "01110", "00100"],
    "terminal": ["11111", "10101", "10011", "10101", "11111"],
    "book": ["11011", "11111", "10101", "10101", "11011"],
    "tape": ["11111", "10001", "11011", "10101", "11111"],
    "weights": ["00000", "11011", "11111", "11011", "00000"],
    "gamepad": ["01110", "11011", "10101", "11111", "10001"],
}


def svg(height, title, body, *, width=WIDTH, style=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">\n'
        f'<title id="title">{escape(title)}</title>\n<style>{CSS}{style}</style>\n'
        f"{body}\n</svg>\n"
    )


def label(x, y, value, size=20, tone="ink", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" class="{tone}" {extra}>'
        f"{escape(str(value))}</text>\n"
    )


def rect(x, y, width, height, tone, extra=""):
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
        f'class="{tone}" {extra}/>'
    )


def frame(height, index, title):
    return (
        rect(0, 0, WIDTH, height, "bg")
        + rect(8.5, 8.5, WIDTH - 17, height - 17, "line", 'fill="none"')
        + rect(25, 23, 35, 25, "panel")
        + label(31, 41, index, 18, "hot")
        + label(75, 43, title, 23, extra='font-weight="bold"')
        + '<path d="M25 61H855" class="line"/>'
        + '<path d="M8.5 23V8.5H23M857 8.5h14.5V23" class="hotstroke" fill="none" stroke-width="2"/>'
    )


def icon(name, x, y, scale=4, tone="violet"):
    return pixel_icon(ICONS[name], x, y, scale, tone)


def pixel_icon(pattern, x, y, scale, tone):
    return "".join(
        rect(x + c * scale, y + r * scale, scale, scale, tone)
        for r, row in enumerate(pattern)
        for c, pixel in enumerate(row)
        if pixel == "1"
    )


def heat_level(count):
    return sum(count >= threshold for threshold in (1, 3, 6, 10))


def calendar_cells(days):
    first = date.fromisoformat(next(iter(days)))
    offset = (first.weekday() + 1) % 7
    for day, count in days.items():
        grid_index = (date.fromisoformat(day) - first).days + offset
        yield grid_index // 7, grid_index % 7, count
