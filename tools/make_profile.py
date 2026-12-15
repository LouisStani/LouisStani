"""Generate the profile README and its images: header, links, about, projects, trophies.

Style: black and white, thin lines, one red accent. Each part is its own image so it can link
where it points (a link per badge, a project to its repository); GitHub's dark page colour is
the background of every image, so in dark mode they read as one page.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from make_banner import BLACK, MUTED, TEXT, WHITE, WIDTH, Fonts, build, svg, text, width

HERE = Path(__file__).parent
STATS = HERE / "stats.json"
MARGIN = 24

PHRASE = ["founding engineer at a startup.", "on the side, i build tools."]
TAGS = "19 · paris · station f · 42"
LINKS = [
    ("x", "https://x.com/lystriq"),
    ("threads", "https://www.threads.com/@lystriq"),
    ("linkedin", "https://www.linkedin.com/in/louis-stanislawek/"),
    ("kindric", "https://github.com/LouisStani/kindric"),
    ("hove", "https://github.com/LouisStani/hove"),
]
LINK_ROW_HEIGHT = 56
CHIP_HEIGHT = 26
CHIP_GAP = 10
TROPHY_LINK = "https://github.com/ryo-ma/github-profile-trophy"

PROJECTS = [
    {
        "name": "kindric",
        "repo": "kindric",
        "logo": HERE / "assets/kindric.svg",
        "lines": [
            "several claude code sessions, across several accounts, side by side.",
            "split panes, tabs, and sessions that talk to each other.",
        ],
        "footer": "rust · linux, macos, windows · gpl-3.0 · built with claude code",
    },
    {
        "name": "hove",
        "repo": "hove",
        "logo": HERE / "assets/hove.svg",
        # No release yet: the pill says so instead of "live".
        "state": "in progress",
        "lines": [
            "one place to keep an eye on your whole homelab.",
            "see what runs, catch what breaks, fix it from your terminal.",
        ],
        "footer": "python · fastapi · mariadb · docker",
    },
]
PROJECT_HEIGHT = 150


def heading(fonts: Fonts, label: str, y: float) -> str:
    """Section title in spaced capitals, centred between two lines."""
    half = width(fonts.mono_bold, label, 16, 4) / 2 + 20
    return (f'<line x1="{MARGIN}" y1="{y - 6}" x2="{WIDTH / 2 - half:.1f}" y2="{y - 6}" stroke="{WHITE}" stroke-opacity="0.5"/>'
            f'<line x1="{WIDTH / 2 + half:.1f}" y1="{y - 6}" x2="{WIDTH - MARGIN}" y2="{y - 6}" stroke="{WHITE}" stroke-opacity="0.5"/>'
            + text(fonts.mono_bold, label, WIDTH / 2, y, 16, WHITE, "middle", 4))


def chip_width(fonts: Fonts, label: str) -> float:
    return round(width(fonts.mono_bold, label.upper(), 11, 1.2) + 30)


def link_cells(fonts: Fonts) -> list[tuple[str, str, float, float]]:
    """(label, url, cell width, chip x in the cell): chips grouped in the middle, the outer cells reach the edges."""
    chips = [chip_width(fonts, label) for label, _ in LINKS]
    left = (WIDTH - sum(chips) - CHIP_GAP * (len(chips) - 1)) / 2
    cells = []
    for i, ((label, url), chip) in enumerate(zip(LINKS, chips)):
        start = 0 if i == 0 else left - CHIP_GAP / 2
        end = WIDTH if i == len(chips) - 1 else left + chip + CHIP_GAP / 2
        cells.append((label, url, end - start, left - start))
        left += chip + CHIP_GAP
    return cells


def link_chip(fonts: Fonts, label: str, cell: float, x: float) -> str:
    chip = chip_width(fonts, label)
    y = 18
    body = (f'<rect x="{x + 0.5:.1f}" y="{y + 0.5}" width="{chip - 1}" height="{CHIP_HEIGHT - 1}" fill="{BLACK}" stroke="#3A3A3A"/>'
            + text(fonts.mono_bold, label.upper(), x + chip / 2, y + 17.5, 11, WHITE, "middle", 1.2))
    return svg(cell, LINK_ROW_HEIGHT, body, label)


def about(fonts: Fonts) -> str:
    body = [heading(fonts, "ABOUT ME", 54)]
    body += [text(fonts.sans, line, WIDTH / 2, 106 + i * 26, 17, TEXT, "middle") for i, line in enumerate(PHRASE)]
    body.append(text(fonts.mono, TAGS, WIDTH / 2, 168, 14, "#9A9A9A", "middle"))
    return svg(WIDTH, 200, "".join(body), " ".join(PHRASE) + " " + TAGS)


def logo(path: Path, x: float, y: float, size: float) -> str:
    """Embed a 512x512 SVG icon, outer <svg> tag replaced to place and size it."""
    inner = path.read_text().split(">", 1)[1].rsplit("</svg>", 1)[0]
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 512 512">{inner}</svg>'


def state_pill(fonts: Fonts, state: str, right: float, top: float) -> str:
    """Release tag filled in white; anything else ("in progress") outlined."""
    pill = width(fonts.mono_bold, state, 12) + 26
    x = right - pill
    filled = state.startswith("v")
    return (f'<rect x="{x:.1f}" y="{top}" width="{pill:.1f}" height="24" rx="12" fill="{WHITE if filled else "none"}" stroke="{WHITE}"/>'
            + text(fonts.mono_bold, state, x + pill / 2, top + 16.5, 12, BLACK if filled else WHITE, "middle"))


def project(fonts: Fonts, item: dict, first: bool) -> str:
    """A project card; the first one carries the PROJECTS title above it."""
    top = 66 if first else 6
    body = [heading(fonts, "PROJECTS", 36)] if first else []
    body += [
        f'<rect x="{MARGIN + 0.5}" y="{top + 0.5}" width="{WIDTH - 2 * MARGIN - 1}" height="{PROJECT_HEIGHT - 1}" fill="{BLACK}" stroke="{WHITE}"/>',
        logo(item["logo"], MARGIN + 20, top + 24, 92),
        text(fonts.mono_bold, item["name"], 160, top + 50, 24, WHITE),
        state_pill(fonts, item["state"], WIDTH - MARGIN - 20, top + 30),
    ]
    body += [text(fonts.sans, line, 160, top + 82 + i * 22, 14.5, "#D6D6D6") for i, line in enumerate(item["lines"])]
    body.append(text(fonts.mono, item["footer"], 160, top + 132, 12, MUTED))
    label = f"{item['name']} ({item['state']}): {' '.join(item['lines'])}"
    return svg(WIDTH, top + PROJECT_HEIGHT + 12, "".join(body), label)


def cup(cx: float, top: float, rank: str, fonts: Fonts) -> str:
    """Line-drawn trophy with its rank inside: filled white for S and above, outlined below."""
    full = rank in ("S", "SS", "SSS", "SECRET")
    bowl = (f"M{cx - 22},{top} H{cx + 22} V{top + 16} Q{cx + 22},{top + 38} {cx},{top + 40} "
            f"Q{cx - 22},{top + 38} {cx - 22},{top + 16} Z")
    handles = (f"M{cx - 22},{top + 6} H{cx - 30} Q{cx - 34},{top + 6} {cx - 34},{top + 12} Q{cx - 34},{top + 24} {cx - 20},{top + 27} "
               f"M{cx + 22},{top + 6} H{cx + 30} Q{cx + 34},{top + 6} {cx + 34},{top + 12} Q{cx + 34},{top + 24} {cx + 20},{top + 27} "
               f"M{cx},{top + 40} V{top + 50}")
    size = {1: 17, 2: 13, 3: 10}.get(len(rank), 8)
    return (f'<path d="{bowl}" fill="{WHITE if full else "none"}" stroke="{WHITE}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<path d="{handles}" fill="none" stroke="{WHITE}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<rect x="{cx - 13}" y="{top + 50}" width="26" height="6" fill="none" stroke="{WHITE}" stroke-width="1.6"/>'
            f'<rect x="{cx - 18}" y="{top + 56}" width="36" height="5" fill="{WHITE}"/>'
            + text(fonts.mono_bold, rank, cx, top + 19 + size / 2.4, size, BLACK if full else WHITE, "middle"))


def trophies(fonts: Fonts, earned: list[dict]) -> str:
    """A shelf of trophy cards: cup and rank, title, number, what the number counts."""
    top, card, gap = 80, 206, 10
    step = (WIDTH - 2 * MARGIN - gap * (len(earned) - 1)) / len(earned)
    body = [heading(fonts, "STATISTICS", 50)]
    for i, trophy in enumerate(earned):
        x = MARGIN + (step + gap) * i
        cx = x + step / 2
        body += [
            f'<rect x="{x + 0.5:.1f}" y="{top + 0.5}" width="{step - 1:.1f}" height="{card - 1}" fill="{BLACK}" stroke="{WHITE}"/>',
            cup(cx, top + 26, trophy["rank"], fonts),
            text(fonts.mono_bold, trophy["title"].upper(), cx, top + 116, 10.5, "#BDBDBD", "middle", 1.0),
            text(fonts.mono_bold, trophy["number"], cx, top + 156, 30, WHITE, "middle"),
            text(fonts.sans, trophy["detail"], cx, top + 180, 12, MUTED, "middle"),
        ]
    label = "github trophies: " + ", ".join(
        f"{t['title']} ({t['rank']}): {t['number']} {t['detail']}" for t in earned) + "."
    return svg(WIDTH, top + card + 24, "".join(body), label)


def alt(image: str) -> str:
    """The aria-label of a generated image, reused as its alt text in the README."""
    start = image.index('aria-label="') + len('aria-label="')
    return image[start:image.index('"', start)]


def build_all(stats: dict) -> tuple[dict[str, str], str]:
    """Return the images by file name, and the README that shows them."""
    fonts = Fonts()
    projects = [{**p, "state": stats["releases"].get(p["repo"], p.get("state", "live"))} for p in PROJECTS]
    images = {"header.svg": build(fonts), "about.svg": about(fonts)}
    row = []
    for label, url, cell, x in link_cells(fonts):
        name = f"link-{label}.svg"
        images[name] = link_chip(fonts, label, cell, x)
        # Percentages rounded down so the row never adds up to more than 100% and wraps.
        percent = int(cell / WIDTH * 100000) / 1000
        row.append(f'<a href="{url}"><img src="assets/{name}" alt="{label}" width="{percent}%"></a>')
    lines = [f'<img src="assets/header.svg" alt="{alt(images["header.svg"])}" width="100%">', "".join(row),
             f'<img src="assets/about.svg" alt="{alt(images["about.svg"])}" width="100%">']
    for i, item in enumerate(projects):
        name = f"project-{item['repo']}.svg"
        images[name] = project(fonts, item, i == 0)
        lines.append(f'<a href="https://github.com/LouisStani/{item["repo"]}"><img src="assets/{name}" alt="{alt(images[name])}" width="100%"></a>')
    images["trophies.svg"] = trophies(fonts, stats["trophies"])
    lines.append(f'<a href="{TROPHY_LINK}"><img src="assets/trophies.svg" alt="{alt(images["trophies.svg"])}" width="100%"></a>')
    # One HTML block: GitHub would wrap a line that starts with <img> in a <p> and its margin.
    return images, "<div>\n" + "\n".join(lines) + "\n</div>\n"


def main() -> None:
    """Usage: make_profile.py <assets dir> <README.md> [stats.json]"""
    if len(sys.argv) < 3:
        raise SystemExit(main.__doc__)
    stats = json.loads((Path(sys.argv[3]) if len(sys.argv) > 3 else STATS).read_text())
    images, readme = build_all(stats)
    out = Path(sys.argv[1])
    for name, image in images.items():
        (out / name).write_text(image)
    Path(sys.argv[2]).write_text(readme)


if __name__ == "__main__":
    main()
