"""Render and validate the GitHub profile and its local preview."""

import argparse
import json
import re
from html import escape
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree

import markdown
import yaml
from PIL import Image

from .artifacts import PROPS, prop
from .generate_arcade import arcade_gif, arcade_static
from .generate_avatar import avatar_gif, avatar_svg, sprite_svg
from .generate_banner import banner
from .generate_radar import radar
from .generate_skill_tree import STAGES, skill_tree
from .generate_statistics import language_shares, metrics, statistics
from .svg import frame, icon, label, rect, svg

ROOT = Path(__file__).resolve().parents[1]
IMAGE_ATTR = re.compile(r'(?:src|srcset)="([^"]+)"')
MARKDOWN_LINK = re.compile(r"\]\(([^)]+)\)")


def config(name):
    return yaml.safe_load(
        (ROOT / "config" / f"{name}.yaml").read_text(encoding="utf-8")
    )


def snapshot(name):
    return json.loads((ROOT / "assets" / f"{name}.json").read_text(encoding="utf-8"))


def character_sheet(profile):
    body = frame(252, "02", "Character profile")
    body += rect(28, 81, 151, 140, "panel")
    body += sprite_svg(46, 91, 4.8)
    body += label(205, 107, profile["name"], 27, extra='font-weight="bold"')
    body += label(205, 136, profile["class"], 18, "violet")
    for index, (field, value) in enumerate(
        [
            ("SPECIALIZATION", profile["specialization"]),
            ("EDUCATION", profile["education"]),
            ("ORIGIN", profile["origin"]),
            ("BASE", profile["base"]),
        ]
    ):
        x = 205 + (index % 2) * 332
        y = 166 + (index // 2) * 45
        body += label(x, y, field, 12, "hot")
        body += label(x, y + 21, value, 17, "ink")
    return svg(252, "Character sheet for Yahya Fergouch.", body)


def quest_emblem(project):
    emblem = project["icon"]
    width = 70 if emblem == "robot" else 28
    if emblem in PROPS:
        art = prop(emblem, 3, 1.5, 1.5 if emblem == "robot" else 1)
    else:
        color = "hot" if project["status"] == "Active" else "violet"
        art = icon(emblem, 6, 6, 3, color)
    return svg(
        38 if emblem == "robot" else 28,
        project["name"],
        rect(0, 0, width, 38 if emblem == "robot" else 28, "panel") + art,
        width=width,
    )


def inventory(profile):
    height = 283
    body = frame(height, "08", "Beyond the terminal")
    for index, (name, interest, _) in enumerate(profile["inventory"]):
        x = 28 + (index % 2) * 419
        y = 80 + (index // 2) * 91
        body += rect(x, y, 405, 76, "panel")
        body += icon(
            ["book", "tape", "weights", "gamepad"][index],
            x + 15,
            y + 21,
            4,
            "hot" if index % 2 else "violet",
        )
        body += prop(
            ("manga", "guitar", "carabiner", "camera")[index],
            x + 354,
            y + 20,
            1.5,
        )
        body += label(x + 51, y + 28, name, 13, "hot")
        body += label(x + 51, y + 53, interest, 15)
    return svg(
        height, "Inventory with books, tapes, training and after-hours interests.", body
    )


def end_screen():
    body = frame(122, "09", "Communication channels")
    body += icon("terminal", 28, 82, 4, "hot")
    body += label(63, 99, "Session saved.", 19, "violet")
    body += label(836, 99, "END OF TRANSMISSION", 14, "dim", 'text-anchor="end"')
    return svg(122, "Session saved. End of transmission.", body)


def picture(name, alt, still=None, width=880):
    image = f'<img width="{width}" src="./assets/{name}" alt="{escape(alt)}">'
    if not still:
        return image
    source = f'  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/{still}">\n'
    return f"<picture>\n{source}  {image}\n</picture>"


def readme(profile, skills, quests, stats):
    attributes = "; ".join(
        f"{name} {level}/5" for name, level in skills["attributes"].items()
    )
    branches = ". ".join(
        f"{branch['name']} {STAGES.index(branch['stage']) + 1}/5, "
        + ", ".join(branch["technologies"])
        for branch in skills["branches"]
    )
    journal = []
    for status in dict.fromkeys(quest["status"] for quest in quests):
        journal.append(f"### {status}")
        for index, quest in enumerate(quests):
            if quest["status"] != status:
                continue
            title = quest["name"]
            if "url" in quest:
                title = f"[{title}]({quest['url']})"
            stack = "\n\n" + " · ".join(quest["stack"]) if quest["stack"] else ""
            emblem_width = 64 if quest["icon"] == "robot" else 22
            emblem_alt = (
                "Pixel robot making a move on a tic-tac-toe board"
                if quest["icon"] == "robot"
                else ""
            )
            journal.append(
                f'#### <img src="./assets/projects/{index + 1:02}.svg" width="{emblem_width}" alt="{emblem_alt}"> {title}\n\n'
                f"{quest['description']}{stack}"
            )
    journal_text = "\n\n".join(journal)
    days = stats["days"]
    metric_text = "; ".join(f"{name}: {count:,}" for name, count in metrics(stats))
    languages = ", ".join(
        f"{name} {share:.1%}" for name, share in language_shares(stats)
    )
    stats_caption = (
        "Activity covers the rolling public calendar. Commit and PR counts use public "
        "repositories, and language shares measure code bytes in owned public non-forks."
    )
    xp = profile["xp"]
    if xp["enabled"]:
        stats_caption += (
            f" Each calendar contribution earns 1 XP. Every {xp['contributions_per_level']} XP "
            "adds a level."
        )
    inventory_notes = "\n".join(
        f"- **{interest}** — {note}" for _, interest, note in profile["inventory"]
    )
    contacts = " · ".join(
        f"[{label}]({url})" for label, url in profile["links"].items()
    )
    return f"""<!-- Generated from config/ and the public snapshots. Edit the YAML or scripts, then run make generate. -->

# {profile["name"]}

{picture("banner.svg", f"{profile['name']} with long dark hair and glasses at a pixel-art terminal overlooking a city at dusk.", "banner-static.svg")}

## 02 · Character profile

{picture("character-sheet.svg", "Character profile card with education, specialization, origin and base.")}

{profile["intro"]}

**{profile["class"]} · {profile["specialization"]}**<br>{profile["education"]} · {profile["origin"]} → {profile["base"]}

**Interests** · {" · ".join(profile["interests"])}

## 03 · Character attributes

{picture("radar-chart.svg", f"Self-assessed skills. {attributes}.")}

Skill ratings are self-assessed.

## 04 · Skill tree

{picture("skill-tree.svg", f"Skill branches. {branches}.")}

## 05 · Quest journal

{journal_text}

## 06 · Player statistics

{picture("statistics.svg", f"GitHub activity {next(iter(days))} to {next(reversed(days))}. {metric_text}. Languages by bytes: {languages or 'No language bytes reported'}.")}

{stats_caption}

## 07 · Arcade mode

{picture("contribution-snake.gif", "A pixel snake collects days with GitHub contributions across a rolling calendar.", "contribution-snake-static.svg")}

[Static arcade calendar](assets/contribution-snake-static.svg) · [GitHub contribution history](https://github.com/users/{profile["github"]}/contributions)

## 08 · Beyond the terminal

{picture("inventory.svg", "Four inventory slots for books, music, training and after-hours interests.")}

{inventory_notes}

## 09 · Communication channels

{contacts}

{picture("end-screen.svg", "Session saved. End of transmission.")}
"""


def validate_readme(contents, generated):
    if len(re.findall(r"^## ", contents, flags=re.MULTILINE)) != 8:
        raise ValueError("README is missing a profile section")
    for link in IMAGE_ATTR.findall(contents) + MARKDOWN_LINK.findall(contents):
        if link.startswith("https://"):
            continue
        path = ROOT / link
        if str(path.relative_to(ROOT)) not in generated and not path.is_file():
            raise ValueError(f"Broken local link: {link}")


def validate_assets(generated):
    for name, data in generated.items():
        if name.endswith(".gif"):
            with Image.open(BytesIO(data)) as image:
                if image.format != "GIF" or image.n_frames < 2:
                    raise ValueError(f"Missing animation frames: {name}")
        if name.endswith(".svg"):
            root = ElementTree.fromstring(data)
            if root.tag != "{http://www.w3.org/2000/svg}svg":
                raise ValueError(f"Invalid SVG asset: {name}")
            for element in root.iter():
                if element.tag.endswith(("}script", "}foreignObject")) or any(
                    key.startswith("on") or key.endswith("href")
                    for key in element.attrib
                ):
                    raise ValueError(
                        f"Unexpected active or external SVG content: {name}"
                    )


def preview(contents):
    markup = markdown.markdown(
        contents,
        extensions=["extra", "sane_lists"],
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Profile README preview</title>
<style>
:root{{color-scheme:light dark;--page:#f6f1ec;--card:#fffdf9;--ink:#27182c;--rule:#e1d5e1;--link:#882b5a}}
@media(prefers-color-scheme:dark){{:root{{--page:#100e15;--card:#17131f;--ink:#f8ecdd;--rule:#57445d;--link:#ff9aaf}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--page);color:var(--ink);font:16px/1.58 system-ui,sans-serif}}
main{{max-width:950px;margin:24px auto;padding:24px clamp(14px,4vw,34px);background:var(--card);border:1px solid var(--rule)}}
h1,h2{{line-height:1.25;border-bottom:1px solid var(--rule);padding-bottom:.35em}}
h2{{margin-top:1.65em}}a{{color:var(--link)}}img{{max-width:100%;height:auto;vertical-align:middle}}
picture{{display:block}}
</style></head><body><main>{markup}</main></body></html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true")
    modes.add_argument("--preview", action="store_true")
    modes.add_argument("--stats-only", action="store_true")
    modes.add_argument("--arcade-only", action="store_true")
    args = parser.parse_args()

    if args.preview:
        contents = (ROOT / "README.md").read_text(encoding="utf-8")
        (ROOT / "preview.html").write_text(preview(contents), encoding="utf-8")
        print("Open preview.html in a browser.")
        return

    generated = {}
    if not args.stats_only:
        days = snapshot("calendar")
        generated.update(
            {
                "assets/contribution-snake.gif": arcade_gif(days),
                "assets/contribution-snake-static.svg": arcade_static(days),
            }
        )
    if not args.arcade_only:
        profile, skills, quests = map(config, ("profile", "skills", "projects"))
        stats = snapshot("github-stats")
        generated.update(
            {
                "README.md": readme(profile, skills, quests, stats),
                "assets/statistics.svg": statistics(stats, profile["xp"]),
            }
        )
        if not args.stats_only:
            generated.update(
                {
                    "assets/character-sheet.svg": character_sheet(profile),
                    "assets/banner.svg": banner(profile),
                    "assets/banner-static.svg": banner(profile, animated=False),
                    "assets/avatar.svg": avatar_svg(),
                    "assets/avatar.gif": avatar_gif(),
                    "assets/radar-chart.svg": radar(skills["attributes"]),
                    "assets/skill-tree.svg": skill_tree(skills["branches"]),
                    "assets/inventory.svg": inventory(profile),
                    "assets/end-screen.svg": end_screen(),
                }
            )
            generated.update(
                {
                    f"assets/projects/{index:02}.svg": quest_emblem(quest)
                    for index, quest in enumerate(quests, 1)
                }
            )
        validate_readme(generated["README.md"], generated)

    validate_assets(generated)
    stale = []
    for name, contents in generated.items():
        path = ROOT / name
        data = contents.encode("utf-8") if isinstance(contents, str) else contents
        if args.check:
            if not path.is_file() or path.read_bytes() != data:
                stale.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    if stale:
        parser.exit(1, f"Run make generate. Stale files: {', '.join(stale)}\n")
    print(f"{'Checked' if args.check else 'Generated'} {len(generated)} profile files.")


if __name__ == "__main__":
    main()
