"""Original hand-drawn pixel sprite shared by SVG and GIF renderers."""

from io import BytesIO

from PIL import Image

from .svg import svg

PALETTE = {
    "x": "#100d19",
    "h": "#29203a",
    "c": "#483751",
    "s": "#8b514d",
    "m": "#c88269",
    "l": "#edaf87",
    "w": "#ffe2ab",
    "p": "#9276ae",
    "v": "#584169",
    "r": "#ae405f",
    "t": "#ef8094",
    "g": "#e2b9a1",
    "f": "#483d45",
    "u": "#25232d",
    "q": "#b38c7c",
}
PIXELS = """
.........xxxxxx.........
.......xxhcchhhxx.......
......xhccccchhhhx......
.....xhccxhchcchhhx.....
.....xhcxllllxchchx.....
....xhcxslllllmxhchx....
....xchxlllllllsxhcx....
....xhcxllllllllxhcx....
...xchhfffffmfffffhcx...
...xhchfquqfffquqfchx...
...xhchfwqqfmfwqqfhcx...
...xchhxfffmlmfffxchx...
...xhchxllllslllxhchx...
..xchchxlshhhslmxchchx..
..xhcchxlsmmmslmxhchhx..
..xchcchxllmllmxhchchx..
..xhchhhxsmmmshhhchchx..
..xhcchchxmmmxhchhchcx..
.xhchhchhxssssxhchhchhx.
.xhchchhchxrrxhchcchhhx.
.xchhchhxrtttrxhchchchx.
.xhchchxpvrrvpvhhchchhx.
..xchhhxvvrrvvvxhhchxx..
..xhhhxvvvrrvvvhxhchx...
...xxxxvphghvhhxxxxxx...
......xxxxxxxxxx........
""".strip().splitlines()


def avatar_pixels(blink=False):
    for y, row in enumerate(PIXELS):
        for x, key in enumerate(row):
            if key != ".":
                if blink and y == 9 and key == "u":
                    key = "q"
                yield x, y, PALETTE[key]


def sprite_svg(x, y, scale):
    pixels = "".join(
        f'<rect x="{px}" y="{py}" width="1" height="1" fill="{color}"/>'
        for px, py, color in avatar_pixels()
    )
    return (
        f'<g transform="translate({x} {y}) scale({scale})" shape-rendering="crispEdges">'
        f'<g class="idle">{pixels}</g></g>'
    )


def avatar_svg():
    return svg(
        120,
        "Pixel portrait of Yahya’s terminal operator",
        sprite_svg(12, 8, 4),
        width=120,
    )


def avatar_gif():
    frames = []
    for bob, blink in ((0, False), (1, False), (1, True), (1, False), (0, False)):
        frame = Image.new("RGBA", (30, 30))
        for x, y, color in avatar_pixels(blink):
            frame.putpixel((x + 3, y + 2 - bob), (*bytes.fromhex(color[1:]), 255))
        frames.append(frame.resize((120, 120), Image.Resampling.NEAREST))
    output = BytesIO()
    frames[0].save(
        output,
        format="GIF",
        save_all=True,
        append_images=frames[1:],
        duration=[1500, 520, 140, 520, 800],
        loop=0,
        disposal=2,
    )
    return output.getvalue()
