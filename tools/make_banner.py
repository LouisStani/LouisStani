"""Profile header: the name over contour lines, one of them red (text converted to paths).

Also holds what every image of the profile shares: page width, colours, fonts, text and svg.
"""

import math
import random
import re
import sys
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
FONTS = HERE / "fonts"

WIDTH = 860
HEADER_HEIGHT = 300
# GitHub's dark page colour: in dark mode the images join into one page.
PAGE = "#0D1117"
BLACK = "#000000"
WHITE = "#FFFFFF"
TEXT = "#EDEDED"
MUTED = "#8A8A8A"
RULE = "#2F2F2F"
# The one colour of the profile: a contour line here and the dot of each logo.
RED = "#FF2A2A"
# Contour line drawn in red: the first one that passes under the name and "</>".
RED_LINE = 6
CONTOURS = 34


class Fonts:
    def __init__(self) -> None:
        self.mono = TTFont(FONTS / "JetBrainsMono-Regular.ttf")
        self.mono_bold = TTFont(FONTS / "JetBrainsMono-Bold.ttf")
        self.sans = TTFont(FONTS / "NotoSans-Regular.ttf")


def text_path(font: TTFont, value: str, x: float, y: float, size: float, spacing: float = 0) -> tuple[str, float]:
    """Return an SVG path for `value` with its baseline at (x, y), and the end x.

    `spacing` is added between characters, as CSS letter-spacing does.
    """
    glyph_set = font.getGlyphSet()
    cmap = font.getBestCmap()
    scale = size / font["head"].unitsPerEm
    pen = SVGPathPen(glyph_set)
    cursor = x
    for i, char in enumerate(value):
        if ord(char) not in cmap:
            raise SystemExit(f"{char!r} in {value!r} is not in the fonts of tools/fonts: subset them again with it")
        glyph = glyph_set[cmap[ord(char)]]
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, cursor, y)))
        cursor += glyph.width * scale + (spacing if i < len(value) - 1 else 0)
    commands = re.sub(r"-?\d+\.\d+", lambda m: f"{float(m.group()):.1f}", pen.getCommands())
    return commands, cursor


def width(font: TTFont, value: str, size: float, spacing: float = 0) -> float:
    return text_path(font, value, 0, 0, size, spacing)[1]


def text(font: TTFont, value: str, x: float, y: float, size: float, fill: str,
         anchor: str = "start", spacing: float = 0, extra: str = "") -> str:
    """Text as a filled path; `anchor` is start, middle or end, as SVG's text-anchor."""
    if anchor != "start":
        x -= width(font, value, size, spacing) / (2 if anchor == "middle" else 1)
    return f'<path d="{text_path(font, value, x, y, size, spacing)[0]}" fill="{fill}"{extra}/>'


def svg(image_width: float, height: float, body: str, label: str) -> str:
    """One image of the profile, on GitHub's dark page colour."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {image_width:g} {height:g}" '
            f'width="{image_width:g}" height="{height:g}" role="img" aria-label="{escape(label)}">'
            f'<rect width="{image_width:g}" height="{height:g}" fill="{PAGE}"/>{body}</svg>\n')


def ridge(rng: random.Random, harmonics: int = 5) -> list[tuple[int, float]]:
    """Smooth line across the width, between -1 and 1: a sum of sines with random phases."""
    phases = [(rng.uniform(0.6, 2.4), rng.uniform(0, 6.28), rng.uniform(0.3, 1)) for _ in range(harmonics)]
    return [(x, sum(a * math.sin(f * x / WIDTH * math.pi * 2 + p) for f, p, a in phases) / harmonics)
            for x in range(0, WIDTH + 11, 10)]


def contours(height: float) -> str:
    """Dunes drawn as contour lines, blending from one ridge at the back to another at the front."""
    rng = random.Random(11)
    back, front = ridge(rng), ridge(rng)
    lines = []
    for k in range(CONTOURS):
        s = k / (CONTOURS - 1)
        top = height * 0.18 + s * height * 0.95
        amplitude = 70 * (1 - s * 0.6)
        d = "M" + " L".join(f"{x} {top + amplitude * (b * (1 - s) + f * s):.1f}" for (x, b), (_, f) in zip(back, front))
        if k == RED_LINE:
            lines.append(f'<path d="{d}" fill="none" stroke="{RED}" stroke-width="1.3"/>')
        else:
            lines.append(f'<path d="{d}" fill="none" stroke="{WHITE}" stroke-opacity="{0.25 + 0.6 * s:.2f}" stroke-width="1"/>')
    return "".join(lines)


def build(fonts: Fonts) -> str:
    """Header image: contour lines, then the name and "</>" on a black halo so the lines pass behind them."""
    halo = f' stroke="{BLACK}" stroke-width="14" stroke-linejoin="round"'
    title = [("lystriq", 84, 44), ("</>", 118, 22)]
    names = "".join(text(fonts.mono, value, WIDTH / 2, y, size, WHITE, "middle", extra=halo) for value, y, size in title)
    names += "".join(text(fonts.mono, value, WIDTH / 2, y, size, WHITE, "middle") for value, y, size in title)
    body = (f'<rect width="{WIDTH}" height="{HEADER_HEIGHT}" fill="{BLACK}"/>'
            f'<svg width="{WIDTH}" height="{HEADER_HEIGHT}">{contours(HEADER_HEIGHT)}</svg>{names}'
            f'<line x1="0" y1="{HEADER_HEIGHT - 0.5}" x2="{WIDTH}" y2="{HEADER_HEIGHT - 0.5}" stroke="{RULE}"/>')
    return svg(WIDTH, HEADER_HEIGHT, body, "lystriq")


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(build(Fonts()))
