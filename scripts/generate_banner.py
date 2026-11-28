"""Draw a twilight city and operator portrait behind the boot terminal."""

import random
from html import escape

from .artifacts import prop
from .generate_avatar import sprite_svg
from .svg import svg

STYLE = """
.idle{animation:breathe 4.8s ease-in-out infinite}
.signal{animation:signal 5s ease-in-out infinite}
.cursor{animation:signal 3.4s ease-in-out infinite}
@keyframes breathe{0%,100%{transform:translateY(0)}50%{transform:translateY(-1px)}}
@keyframes signal{0%,100%{opacity:.95}50%{opacity:.45}}
"""


def banner(profile, animated=True):
    rng = random.Random(23)
    stars = "".join(
        f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="{color}"/>'
        for x, y, size, color in (
            (
                rng.randrange(31, 850, 4),
                rng.randrange(42, 193, 4),
                rng.choice((2, 2, 3, 4)),
                rng.choice(("#654358", "#9d636f", "#e7ac9c")),
            )
            for _ in range(67)
        )
    )
    city = []
    for y, color, windows in ((228, "#322139", "#684358"), (258, "#1b1426", "#634354")):
        x = 12
        while x < 859:
            width = min(rng.randrange(8, 19) * 4, 868 - x)
            roof = y - rng.randrange(4, 16) * 4
            city.append(
                f'<path d="M{x} {y}V{roof}h{width}V{y + 34}H{x}Z" fill="{color}"/>'
            )
            for row in range(roof + 8, y + 8, 12):
                for col in range(x + 6, x + width - 4, 12):
                    if rng.random() < 0.29:
                        city.append(
                            f'<rect x="{col}" y="{row}" width="4" height="3" fill="{windows}"/>'
                        )
            x += width + rng.randrange(0, 4) * 4
    sunset = "".join(
        f'<rect x="{x}" y="{y}" width="{w}" height="10" fill="{c}"/>'
        for x, y, w, c in [
            (705, 54, 54, "#f7aa96"),
            (687, 64, 90, "#ee9789"),
            (677, 74, 110, "#e58481"),
            (669, 84, 126, "#dd737b"),
            (665, 94, 134, "#d76978"),
            (661, 104, 142, "#c65a72"),
            (661, 117, 142, "#b9516a"),
            (665, 131, 134, "#a04565"),
            (673, 146, 118, "#894060"),
            (685, 163, 94, "#76385a"),
        ]
    )
    terminal = escape(profile["terminal"])
    title = escape(profile["name"])
    specialization = escape(profile["specialization"].upper())
    return svg(
        320,
        f"{profile['name']}. {profile['specialization']}. Pixel-art terminal at dusk.",
        f"""
<defs>
  <linearGradient id="sky" x2="0" y2="1">
    <stop stop-color="#171222"/><stop offset=".62" stop-color="#482943"/>
    <stop offset="1" stop-color="#743c54"/>
  </linearGradient>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
    <path d="M0 3.5h4" stroke="#110d16" opacity=".18"/>
  </pattern>
  <clipPath id="screen"><rect x="12" y="12" width="856" height="296"/></clipPath>
</defs>
<rect width="880" height="320" fill="#120f19"/>
<g clip-path="url(#screen)">
  <rect x="12" y="12" width="856" height="296" fill="url(#sky)"/>
  <g shape-rendering="crispEdges">{stars}{sunset}{"".join(city)}</g>
  <path d="M12 280H868V308H12Z" fill="#16101e" opacity=".98"/>
  <path d="M12 279.5H868M12 35.5H868" stroke="#634253"/>
  <rect x="12" y="12" width="856" height="23" fill="#17111f"/>
  <path d="M526 280L590 225M562 280L623 225M868 245H563M868 258H548M868 270H537"
        stroke="#814b6a" opacity=".45"/>
  <rect x="34" y="62" width="545" height="183" fill="#151019" fill-opacity=".95" stroke="#9b657e"/>
  <path d="M34 83V62H55M558 245h21v-21" stroke="#f3899b" stroke-width="2" fill="none"/>
  <path d="M55 174H558" stroke="#594052"/>
  <rect x="650" y="217" width="165" height="25" fill="#211728" stroke="#a26483"/>
  <path d="M635 229l17-12h161l16 12-16 13H652Z" fill="#5a375b"/>
  <path d="M647 230h170m-154 7h138" stroke="#ae6c93"/>
  {prop("sword", 800, 118, 3.15, 16)}
  {sprite_svg(668, 85, 5.4)}
  {prop("carabiner", 548, 220, 0.9, 14)}
  {prop("guitar", 582, 192, 2.65, 10)}
  {prop("camera", 631, 239, 1.5)}
  {prop("manga", 803, 247, 1.2, -10)}
  <rect width="880" height="320" fill="url(#scan)"/>
  <g fill="#e9c9cf" font-size="12" letter-spacing="2">
    <text x="30" y="28">PROFILE TERMINAL</text>
    <text x="849" y="28" text-anchor="end">01 / START SCREEN</text>
    <text x="31" y="298">MOROCCO / FRANCE</text>
  </g>
  <rect class="signal" x="747" y="289" width="7" height="7" fill="#ff889d"/>
  <text x="769" y="298" font-size="12" fill="#eac7cf">LINK READY</text>
  <text x="55" y="101" font-size="18" fill="#f58ba2">$ {terminal}</text>
  <text x="52" y="155" font-size="53" font-weight="bold" letter-spacing="-2" fill="#6b3e62">{title}</text>
  <text x="52" y="152" font-size="53" font-weight="bold" letter-spacing="-2" fill="#fff0dc">{title}</text>
  <text x="56" y="213" font-size="20" letter-spacing="2" font-weight="bold" fill="#d8b7de">{specialization}</text>
  <rect class="cursor" x="55" y="223" width="11" height="5" fill="#fb8ea4"/>
</g>
<rect x="11.5" y="11.5" width="857" height="297" fill="none" stroke="#8f5c76"/>
<path d="M11.5 26v-14.5H26M854 308.5h14.5V294" stroke="#fe8ca0" stroke-width="2" fill="none"/>
""",
        style=STYLE if animated else "",
    )
