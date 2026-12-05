#!/usr/bin/env python3
"""Today's News in One Image - Sunday 6 December 2026.

A pure-stdlib Python program that draws a single newspaper front page
(1024x1024 PNG) summing up the world news of Sunday 6 December 2026.
No third-party libraries, no network at runtime: every story is baked
into this file, drawn with a small embedded 5x7 bitmap font and a
hand-rolled PNG encoder (zlib + struct only).

Run:  python3 main.py
Writes: /output/entry.png  (1024x1024, well under 1 MiB)

Stories (all verified against real reporting published 5 December 2026,
the news cycle this Sunday edition sums up; each card names its source):
  LEAD   Reko Diq mine siege, Pakistan - Associated Press
  FUJIAN Tunnel fire kills 26, China - CCTV / state media
  HORMUZ US F-16 down near Strait of Hormuz - US Central Command / CBS
  KYIV   Russian strikes on Kyiv - Kyiv Post
  MARKETS Nvidia filing delay sinks stocks - Associated Press
  CLIMATE Strongest El Nino on record - World Meteorological Organization
  BRIEFS Gambia votes (Reuters); Bolton jailed (AP); crypto slump (Axios)
"""

import os
import struct
import zlib

W, H = 1024, 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)   # newsprint cream
INK = (24, 24, 22)        # near-black ink
RED = (172, 32, 28)       # headline red
NAVY = (28, 52, 88)       # deep blue
SKY = (168, 196, 222)     # pale sky blue
SEA = (46, 110, 158)      # sea blue
SAND = (214, 178, 120)    # desert sand
ROCK = (150, 104, 62)     # desert rock brown
DARK = (52, 44, 38)       # dark brown-grey
GREY = (120, 116, 108)    # mid grey
LGREY = (206, 200, 188)   # light grey
ORANGE = (232, 116, 24)   # flame orange
GOLD = (238, 178, 48)     # flame gold / sun
GREEN = (46, 110, 58)     # tree green
CREAM = (252, 248, 238)   # card background
RULE = (24, 24, 22)

# ------------------------------------------------- 5x7 bitmap font (own work)
# Each glyph is 7 rows of 5 bits, '1' = ink. Only the characters the
# page actually uses are defined; anything else renders as a blank.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "10001", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
}


# ------------------------------------------------------------ framebuffer
FB = bytearray(W * H * 3)
for _y in range(H):
    for _x in range(W):
        _i = (_y * W + _x) * 3
        FB[_i], FB[_i + 1], FB[_i + 2] = PAPER


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        FB[i], FB[i + 1], FB[i + 2] = c


def rect(x, y, w, h, c):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        r, g, b = c
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            FB[i], FB[i + 1], FB[i + 2] = r, g, b


def hline(x, y, w, c):
    rect(x, y, w, 1, c)


def vline(x, y, h, c):
    rect(x, y, 1, h, c)


def line(x0, y0, x1, y1, c, thick=1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        for a in range(thick):
            for b in range(thick):
                px(x0 + a, y0 + b, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, c, fill=True):
    if fill:
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            rect(cx - dx, yy, 2 * dx + 1, 1, c)
    else:
        steps = max(24, 4 * r)
        for k in range(steps):
            import math
            a = 2 * math.pi * k / steps
            px(cx + int(r * math.cos(a)), cy + int(r * math.sin(a)), c)


def poly(points, c):
    """Scanline-filled polygon."""
    points = [(int(px_), int(py_)) for px_, py_ in points]
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)


def half_ellipse_top(cx, cy, rx, ry, c):
    """Fill the upper half of an ellipse (dome), top at cy - ry."""
    import math
    for dy in range(0, ry + 1):
        y = cy - dy
        hw = int(rx * math.sqrt(max(0.0, 1.0 - (dy / ry) ** 2)))
        rect(cx - hw, y, 2 * hw + 1, 1, c)


def tri(x0, y0, x1, y1, x2, y2, c):
    poly([(x0, y0), (x1, y1), (x2, y2)], c)


# ------------------------------------------------------------------- text
def char_advance(scale, tracking=None):
    """Pixel advance per character. Body text uses tracking=1 (tight)."""
    if tracking is None:
        return 6 * scale
    return 5 * scale + tracking


def text_width(s, scale, tracking=None):
    if not s:
        return 0
    adv = char_advance(scale, tracking)
    return len(s) * adv - (adv - 5 * scale)


def draw_text(x, y, s, scale, c, tracking=None):
    """Draw string with its top-left at (x, y). Returns x after last char."""
    adv = char_advance(scale, tracking)
    cx = x
    for ch in s:
        g = FONT.get(ch)
        if g:
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '1':
                        rect(cx + col * scale, y + r * scale, scale, scale, c)
        cx += adv
    return cx


def draw_text_centered(cx, y, s, scale, c, tracking=None):
    x = cx - text_width(s, scale, tracking) // 2
    draw_text(x, y, s, scale, c, tracking)
    return x


def wrap(text, scale, width, tracking=None):
    """Greedy word wrap; returns a list of lines fitting `width` px."""
    adv = char_advance(scale, tracking)
    max_chars = max(1, width // adv)
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            # long single word: hard-split it
            while len(word) > max_chars:
                lines.append(word[:max_chars])
                word = word[max_chars:]
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(x, y, text, scale, width, c, line_h, tracking=None, max_lines=None):
    lines = wrap(text, scale, width, tracking)
    if max_lines is not None:
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        draw_text(x, y + i * line_h, ln, scale, c, tracking)
    return len(lines)


# -------------------------------------------------------------------- PNG
def _chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def write_png(path, w, h, fb):
    raw = bytearray()
    row = w * 3
    for y in range(h):
        raw.append(0)  # filter: None
        raw += fb[y * row:(y + 1) * row]
    comp = zlib.compress(bytes(raw), 9)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", comp)
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)
    return len(png)


# ------------------------------------------------------------------ scenes
def scene_mine(x, y, w, h):
    """Reko Diq: desert mountains, mine headframe, harsh sun."""
    rect(x, y, w, h, (238, 226, 196))
    circle(x + w - 26, y + 20, 13, GOLD)
    # far mountains
    poly([(x, y + h), (x + w * 0.22, y + h * 0.45), (x + w * 0.45, y + h),
          (x + w * 0.62, y + h * 0.38), (x + w * 0.85, y + h),
          (x + w, y + h * 0.55), (x + w, y + h)], (196, 158, 104))
    # near ridge
    poly([(x, y + h), (x + w * 0.30, y + h * 0.62), (x + w * 0.70, y + h),
          (x + w, y + h * 0.70), (x + w, y + h)], SAND)
    # ground
    rect(x, y + int(h * 0.82), w, h - int(h * 0.82), (176, 138, 88))
    # mine headframe (dark silhouette)
    bx, by = x + int(w * 0.42), y + int(h * 0.30)
    line(bx, by + 92, bx + 26, by, DARK, 3)
    line(bx + 62, by + 92, bx + 36, by, DARK, 3)
    line(bx + 8, by + 66, bx + 54, by + 66, DARK, 3)
    line(bx + 14, by + 40, bx + 48, by + 40, DARK, 3)
    circle(bx + 31, by + 6, 8, DARK)
    rect(bx - 34, by + 76, 30, 16, DARK)
    rect(bx + 66, by + 80, 24, 12, DARK)
    # dust puffs
    circle(x + int(w * 0.80), y + int(h * 0.86), 5, (222, 200, 160))
    circle(x + int(w * 0.86), y + int(h * 0.88), 4, (222, 200, 160))


def scene_tunnel(x, y, w, h):
    """Fujian: highway tunnel mouth, flames, smoke."""
    rect(x, y, w, h, (58, 62, 70))
    # tunnel mouth: dark arch (rect + elliptical dome), fully inside the box
    mx0, mx1 = x + int(w * 0.18), x + int(w * 0.82)
    my = y + int(h * 0.38)
    rect(mx0, my, mx1 - mx0, y + h - my, (18, 18, 20))
    half_ellipse_top((mx0 + mx1) // 2, my, (mx1 - mx0) // 2, int(h * 0.34), (18, 18, 20))
    # flames inside the mouth - tall, so they read at small size
    tri(x + int(w * 0.30), y + h - 6, x + int(w * 0.40), y + int(h * 0.34),
        x + int(w * 0.50), y + h - 6, ORANGE)
    tri(x + int(w * 0.52), y + h - 6, x + int(w * 0.62), y + int(h * 0.44),
        x + int(w * 0.72), y + h - 6, GOLD)
    tri(x + int(w * 0.40), y + h - 6, x + int(w * 0.48), y + int(h * 0.58),
        x + int(w * 0.58), y + h - 6, RED)
    # smoke curling out of the arch
    circle(x + int(w * 0.30), y + int(h * 0.18), 5, (150, 148, 142))
    circle(x + int(w * 0.24), y + int(h * 0.10), 4, (170, 168, 162))
    circle(x + int(w * 0.72), y + int(h * 0.16), 5, (150, 148, 142))
    # road with dashes
    rect(x, y + h - 8, w, 8, (90, 88, 84))
    for i in range(4):
        rect(x + 6 + i * (w // 4), y + h - 5, w // 8, 2, (240, 238, 230))


def scene_hormuz(x, y, w, h):
    """Strait of Hormuz: sea, jet silhouette, rescue drone boat."""
    rect(x, y, w, int(h * 0.55), SKY)
    circle(x + w - 22, y + 14, 10, GOLD)
    rect(x, y + int(h * 0.55), w, h - int(h * 0.55), SEA)
    # waves
    for i, wy in enumerate((0.62, 0.74, 0.86)):
        yy = y + int(h * wy)
        for k in range(6):
            xx = x + 4 + k * (w // 6) + (6 if i % 2 else 0)
            hline(xx, yy, w // 12, (210, 228, 240))
    # jet silhouette: long fuselage, swept wing, tail fin (nose right)
    jx, jy = x + int(w * 0.16), y + int(h * 0.30)
    poly([(jx, jy + 3), (jx + 58, jy - 3), (jx + 70, jy + 1), (jx + 58, jy + 5),
          (jx + 30, jy + 7), (jx + 6, jy + 6)], DARK)
    tri(jx + 26, jy + 2, jx + 38, jy - 14, jx + 44, jy + 2, DARK)
    tri(jx + 30, jy + 5, jx + 40, jy + 16, jx + 46, jy + 5, DARK)
    # drone boat with wake
    bx, by = x + int(w * 0.58), y + int(h * 0.78)
    poly([(bx, by), (bx + 44, by), (bx + 38, by + 9), (bx + 6, by + 9)], (240, 240, 236))
    rect(bx + 16, by - 7, 12, 7, DARK)
    line(bx - 14, by + 11, bx - 2, by + 11, (210, 228, 240), 2)
    line(bx + 48, by + 11, bx + 60, by + 11, (210, 228, 240), 2)


def scene_kyiv(x, y, w, h):
    """Kyiv: dusk skyline, Christmas tree with star."""
    rect(x, y, w, h, (44, 52, 82))
    circle(x + w - 20, y + 12, 8, (232, 226, 200))
    # skyline blocks
    heights = (0.42, 0.58, 0.34, 0.62, 0.46, 0.55)
    bw = w // 6
    for i, hh in enumerate(heights):
        bx = x + i * bw
        bh = int(h * hh)
        rect(bx + 1, y + h - bh, bw - 2, bh, (24, 26, 34))
        for wy in range(y + h - bh + 5, y + h - 4, 9):
            for wx in (bx + 4, bx + bw - 8):
                if (wx + wy) % 3 == 0:
                    rect(wx, wy, 3, 3, GOLD)
    # Christmas tree, right side
    tx = x + int(w * 0.74)
    ty = y + int(h * 0.30)
    tri(tx - 14, ty + 22, tx, ty, tx + 14, ty + 22, GREEN)
    tri(tx - 18, ty + 34, tx, ty + 12, tx + 18, ty + 34, GREEN)
    tri(tx - 22, ty + 46, tx, ty + 22, tx + 22, ty + 46, GREEN)
    rect(tx - 3, ty + 46, 6, 6, (110, 70, 40))
    circle(tx, ty - 3, 3, GOLD)
    circle(tx - 8, ty + 28, 2, RED)
    circle(tx + 9, ty + 38, 2, GOLD)


def scene_markets(x, y, w, h):
    """Markets: falling bars and a red down-arrow."""
    rect(x, y, w, h, CREAM)
    # axes
    line(x + 8, y + h - 10, x + w - 6, y + h - 10, INK, 2)
    line(x + 8, y + 6, x + 8, y + h - 10, INK, 2)
    # bars, falling left to right
    bars = (0.82, 0.66, 0.72, 0.48, 0.30)
    bw = (w - 24) // 5
    for i, frac in enumerate(bars):
        bh = int((h - 22) * frac)
        rect(x + 12 + i * bw, y + h - 10 - bh, bw - 5, bh, RED)
    # down arrow
    ax, ay = x + 12, y + 10
    line(ax, ay, ax + w - 30, ay + h - 26, RED, 3)
    tri(x + w - 34, y + h - 30, x + w - 20, y + h - 30, x + w - 27, y + h - 16, RED)


def scene_elnino(x, y, w, h):
    """El Nino: blazing sun over a warming sea, thermometer."""
    rect(x, y, w, h, (250, 238, 205))
    # sun with rays, sized to the box so nothing spills outside it
    sx, sy = x + int(w * 0.30), y + int(h * 0.46)
    r_out, r_mid, r_in = max(6, int(h * 0.42)), max(5, int(h * 0.32)), max(4, int(h * 0.24))
    for k in range(8):
        import math
        a = math.pi * k / 4
        line(sx + int(r_mid * math.cos(a)), sy + int(r_mid * math.sin(a)),
             sx + int(r_out * math.cos(a)), sy + int(r_out * math.sin(a)), ORANGE, 2)
    circle(sx, sy, r_in + 3, ORANGE)
    circle(sx, sy, r_in, GOLD)
    # sea
    rect(x, y + int(h * 0.62), w, h - int(h * 0.62), SEA)
    for i, wy in enumerate((0.70, 0.82, 0.93)):
        yy = y + int(h * wy)
        for k in range(6):
            xx = x + 4 + k * (w // 6) + (6 if i % 2 else 0)
            hline(xx, yy, w // 12, (210, 228, 240))
    # thermometer, right side - wide tube, big bulb, reads at small size
    tx = x + int(w * 0.82)
    tube_top, tube_bot = y + 6, y + int(h * 0.58)
    rect(tx - 5, tube_top, 10, tube_bot - tube_top, INK)
    rect(tx - 4, tube_top + 1, 8, tube_bot - tube_top - 2, (240, 240, 236))
    rect(tx - 3, tube_bot - int(h * 0.30), 6, int(h * 0.30), RED)
    circle(tx, tube_bot + 7, 10, RED)
    circle(tx, tube_bot + 7, 5, (200, 40, 30))
    rect(tx - 8, tube_top, 3, 4, INK)
    rect(tx + 5, tube_top, 3, 4, INK)


# ------------------------------------------------------------------ layout
M = 20            # page margin
CW = W - 2 * M    # content width = 984


def card(x, y, w, h, kicker, headline, body, source, scene):
    """One story card: kicker, headline, scene, body, source line."""
    rect(x, y, w, h, CREAM)
    # hairline border
    hline(x, y, w, INK)
    hline(x, y + h - 1, w, INK)
    vline(x, y, h, INK)
    vline(x + w - 1, y, h, INK)
    ix = x + 10
    iw = w - 20
    draw_text(ix, y + 9, kicker, 2, RED, tracking=1)
    hy = y + 27
    for i, ln in enumerate(headline):
        draw_text(ix, hy + i * 21, ln, 3, INK)
    sy = hy + len(headline) * 21 + 5
    scene(ix, sy, iw, 48)
    by = sy + 48 + 5
    n = draw_para(ix, by, body, 2, iw, INK, 16, tracking=1, max_lines=5)
    draw_text(ix, y + h - 20, source, 2, RED, tracking=1)
    return n


def masthead():
    rect(M, 18, CW, 3, INK)
    rect(M, 23, CW, 1, INK)
    draw_text_centered(W // 2, 32, "THE WORLD IN ONE PAGE", 6, INK)
    draw_text(M, 86, "VOL. I - No. 340", 2, INK, tracking=1)
    draw_text_centered(W // 2, 86, "SUNDAY 6 DECEMBER 2026", 2, INK, tracking=1)
    right = "ONE PAGE - SIX STORIES"
    draw_text(W - M - text_width(right, 2, tracking=1), 86, right, 2, INK, tracking=1)
    rect(M, 106, CW, 3, INK)
    rect(M, 111, CW, 1, INK)


def lead():
    x, y, w, h = M, 120, CW, 308
    rect(x, y, w, h, CREAM)
    hline(x, y, w, INK)
    hline(x, y + h - 1, w, INK)
    vline(x, y, h, INK)
    vline(x + w - 1, y, h, INK)
    ix = x + 14
    draw_text(ix, y + 12, "PAKISTAN - BALOCHISTAN", 2, RED, tracking=1)
    draw_text(ix, y + 32, "HOSTAGES HELD AS GUNMEN", 4, INK)
    draw_text(ix, y + 64, "STORM PAKISTAN GOLD MINE", 4, INK)
    # body left, scene right
    body = (
        "Separatist gunmen stormed the Reko Diq copper and gold mine camp "
        "in Balochistan before dawn on Saturday, killing five people and "
        "seizing about two dozen hostages, officials said. "
        "Security forces rescued 950 people from the camp, the provincial "
        "chief minister said. The Balochistan Liberation Front claimed the "
        "attack; Australia said two of its citizens are among the hostages."
    )
    bw = 590
    draw_para(ix, y + 112, body, 2, bw, INK, 17, tracking=1, max_lines=10)
    scene_mine(x + w - 14 - 360, y + 112, 360, 168)
    draw_text(ix, y + h - 22, "SOURCE: ASSOCIATED PRESS - 6 DECEMBER 2026",
              2, RED, tracking=1)


def briefs_band(y, h):
    x, w = M, CW
    rect(x, y, w, h, CREAM)
    hline(x, y, w, INK)
    hline(x, y + h - 1, w, INK)
    vline(x, y, h, INK)
    vline(x + w - 1, y, h, INK)
    draw_text(x + 10, y + 9, "IN BRIEF", 2, RED, tracking=1)
    text = (
        "GAMBIA VOTES: Gambians voted for president as Barrow seeks a third "
        "term. (Reuters)   BOLTON JAILED: Ex-Trump aide John Bolton gets six "
        "months over classified papers. (AP)   CRYPTO SLUMP: $200bn wiped off "
        "crypto in a day as 500,000 traders are liquidated. (Axios)"
    )
    draw_para(x + 10, y + 28, text, 2, w - 20, INK, 16, tracking=1, max_lines=4)


def build():
    masthead()
    lead()
    # row 2: two half-width cards
    y2, h2 = 436, 228
    w2 = (CW - 12) // 2
    card(M, y2, w2, h2,
         "CHINA - FUJIAN",
         ["TUNNEL FIRE KILLS 26", "IN FUJIAN, CHINA"],
         "A truck caught fire in an expressway tunnel in Fujian on Friday "
         "evening. The blaze spread to other vehicles; 26 people died, "
         "mostly from smoke, state media said.",
         "SOURCE: CCTV - 6 DEC 2026",
         scene_tunnel)
    card(M + w2 + 12, y2, w2, h2,
         "GULF - STRAIT OF HORMUZ",
         ["F-16 DOWN IN THE GULF", "PILOT RESCUED AT SEA"],
         "A US F-16 went down near the Strait of Hormuz on Friday. The pilot "
         "was rescued by a drone boat, US Central Command said. A US official "
         "blamed a missile; Iran said friendly fire.",
         "SOURCE: US CENTRAL COMMAND - 6 DEC 2026",
         scene_hormuz)
    # row 3: three third-width cards
    y3, h3 = 672, 228
    w3 = (CW - 24) // 3
    card(M, y3, w3, h3,
         "UKRAINE - KYIV",
         ["STRIKES HIT KYIV", "ON FRIDAY NIGHT"],
         "Russian strikes killed four in Kyiv and Kaniv on Friday; a drone "
         "near a Christmas tree wounded five, the Kyiv Post said.",
         "SOURCE: KYIV POST",
         scene_kyiv)
    card(M + w3 + 12, y3, w3, h3,
         "MARKETS - NEW YORK",
         ["NVIDIA DRAGS", "MARKETS DOWN"],
         "Nvidia fell 8% after delaying its filing; the S&P 500 lost "
         "1.5%, the Nasdaq 2.4%. US firms cut 6,000 jobs in November.",
         "SOURCE: ASSOC. PRESS",
         scene_markets)
    card(M + 2 * (w3 + 12), y3, w3, h3,
         "CLIMATE - WORLD",
         ["RECORD EL NINO", "ON RECORD"],
         "The UN weather agency called this El Nino the strongest since "
         "1950. Harvests and food prices are at risk.",
         "SOURCE: WMO - 6 DEC 2026",
         scene_elnino)
    briefs_band(908, 96)


def main():
    build()
    os.makedirs("/output", exist_ok=True)
    size = write_png(OUT, W, H, FB)
    print("wrote %s (%dx%d, %d bytes)" % (OUT, W, H, size))


if __name__ == "__main__":
    main()
