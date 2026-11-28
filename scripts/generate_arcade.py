"""Generate a daily Snake replay and a static view of the public contribution calendar."""

from io import BytesIO

from PIL import Image, ImageDraw

from .svg import calendar_cells, frame, heat_level, label, rect, svg

COLORS = ["#282130", "#603d68", "#945580", "#cb697f", "#ffa1a7"]
STEP = 15
X, Y = 44, 34


def snake_route(columns):
    return [
        (x, y)
        for x in range(columns)
        for y in (range(7) if x % 2 == 0 else range(6, -1, -1))
    ]


def arcade_static(days):
    body = frame(215, "07", "Arcade / Snake")
    for x, y, count in calendar_cells(days):
        body += rect(X + x * STEP, 76 + y * STEP, 12, 12, f"h{heat_level(count)}")
    body += label(X, 193, f"{next(iter(days))} → {next(reversed(days))}", 15, "dim")
    return svg(215, "Static arcade calendar of public GitHub contributions.", body)


def arcade_gif(days):
    cells = {(x, y): count for x, y, count in calendar_cells(days)}
    route = snake_route(max(x for x, _ in cells) + 1)
    base = Image.new("RGB", (880, 158), "#14111b")
    paint = ImageDraw.Draw(base)
    paint.rectangle((8, 8, 871, 149), outline="#594761")
    paint.line((8, 19, 8, 8, 20, 8), fill="#ff859b", width=2)
    paint.line((859, 149, 871, 149, 871, 137), fill="#ff859b", width=2)
    for (x, y), count in cells.items():
        px, py = X + STEP * x, Y + STEP * y
        paint.rectangle((px, py, px + 11, py + 11), fill=COLORS[heat_level(count)])
    frames = [base.copy()]
    durations = [1300]
    board = base.copy()
    paint = ImageDraw.Draw(board)
    for i, (x, y) in enumerate(route):
        px, py = X + STEP * x, Y + STEP * y
        if cells.get((x, y)):
            paint.rectangle((px, py, px + 11, py + 11), fill=COLORS[0])
        if i % 2 and i < len(route) - 1:
            continue
        frame = board.copy()
        snake = ImageDraw.Draw(frame)
        points = [
            (X + STEP * sx + 5, Y + STEP * sy + 5)
            for sx, sy in route[max(0, i - 6) : i + 1]
        ]
        if len(points) > 1:
            snake.line(points, fill="#c6a9ee", width=7)
        hx, hy = points[-1]
        snake.rectangle((hx - 5, hy - 5, hx + 5, hy + 5), fill="#f8ecdd")
        for offset in (-2, 2):
            snake.point((hx + 2, hy + offset), fill="#14111b")
        frames.append(frame)
        durations.append(65)
    durations[-1] = 1000
    output = BytesIO()
    frames[0].save(
        output,
        format="GIF",
        append_images=frames[1:],
        save_all=True,
        loop=0,
        duration=durations,
        optimize=True,
    )
    return output.getvalue()
