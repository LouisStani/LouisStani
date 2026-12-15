"""The README and its images, built from a sample of stats.json."""

import re

from make_banner import WIDTH
from make_profile import LINKS, PROJECTS, build_all

STATS = {
    "releases": {"kindric": "v1.0.0"},
    "trophies": [
        {"rank": "S", "name": "commits", "title": "super committer", "number": "1,600+", "detail": "commits in 12 months"},
        {"rank": "C", "name": "stars", "title": "first star", "number": "3", "detail": "stars on my projects"},
        {"rank": "?", "name": "experience", "title": "not yet", "number": "2026", "detail": "on github since then"},
    ],
}


def test_readme_shows_every_image_once() -> None:
    images, readme = build_all(STATS)
    shown = re.findall(r'src="assets/([^"]+)"', readme)
    assert sorted(shown) == sorted(images)


def test_link_row_fits_on_one_line() -> None:
    _, readme = build_all(STATS)
    row = next(line for line in readme.splitlines() if "link-x.svg" in line)
    widths = [float(w) for w in re.findall(r'width="([\d.]+)%"', row)]
    assert len(widths) == len(LINKS)
    assert 99.9 < sum(widths) <= 100
    assert " " not in row.replace("<a href", "").replace("<img src", "").replace('" alt', "").replace('" width', "")


def test_link_cells_cover_the_width() -> None:
    images, _ = build_all(STATS)
    cells = [float(re.search(r'width="([\d.]+)"', images[f"link-{label}.svg"]).group(1)) for label, _ in LINKS]
    assert abs(sum(cells) - WIDTH) < 0.01


def test_release_replaces_the_state_and_alt_text_matches() -> None:
    images, readme = build_all(STATS)
    assert 'aria-label="kindric (v1.0.0): ' in images["project-kindric.svg"]
    assert 'aria-label="hove (in progress): ' in images[f"project-{PROJECTS[1]['repo']}.svg"]
    assert 'alt="kindric (v1.0.0): ' in readme
    assert "first star (C): 3 stars on my projects" in images["trophies.svg"]
