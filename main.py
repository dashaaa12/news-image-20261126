#!/usr/bin/env python3
"""The Daily Sum: a one-page visual summary of 26 November 2026 world news."""

import os
import struct
import zlib

W = 1024
H = 1024

CREAM = (248, 242, 226)
PAPER = (255, 252, 244)
INK = (28, 28, 32)
NAVY = (31, 58, 95)
RED = (178, 34, 34)
BLUE = (37, 99, 160)
YELLOW = (242, 183, 7)
ORANGE = (232, 116, 23)
GRAY = (120, 128, 136)
LIGHT_BLUE = (205, 224, 240)
LIGHT_YELLOW = (252, 231, 160)

PIX = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PIX[i] = color[0]
        PIX[i + 1] = color[1]
        PIX[i + 2] = color[2]


def fill_rect(x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = yy * W * 3
        for xx in range(x0, x1):
            i = base + xx * 3
            PIX[i] = color[0]
            PIX[i + 1] = color[1]
            PIX[i + 2] = color[2]


def rect_outline(x, y, w, h, color, t=3):
    fill_rect(x, y, w, t, color)
    fill_rect(x, y + h - t, w, t, color)
    fill_rect(x, y, t, h, color)
    fill_rect(x + w - t, y, t, h, color)


def fill_circle(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                set_px(xx, yy, color)


def circle_outline(cx, cy, r, color, t=3):
    for yy in range(cy - r - t, cy + r + t + 1):
        for xx in range(cx - r - t, cx + r + t + 1):
            d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if (r - t) * (r - t) <= d2 <= (r + t) * (r + t):
                set_px(xx, yy, color)


def draw_line(x0, y0, x1, y1, color, t=3):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = max(1, t // 2)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        fill_circle(x, y, r, color)


def _inside_polygon(x, y, pts):
    inside = False
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        if (y0 > y) != (y1 > y):
            x_cross = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
            if x < x_cross:
                inside = not inside
    return inside


def fill_polygon(pts, color):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for yy in range(min(ys), max(ys) + 1):
        for xx in range(min(xs), max(xs) + 1):
            if _inside_polygon(xx, yy, pts):
                set_px(xx, yy, color)


def polygon_outline(pts, color, t=3):
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        draw_line(x0, y0, x1, y1, color, t)


FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
    "Y": ("10001", "01010", "00100", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "/": ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    ":": ("00000", "00100", "00100", "00000", "00100", "00100", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00110", "00110"),
}


def text_width(text, scale):
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def draw_text(x, y, text, scale, color):
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    fill_rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale


def draw_centered(y, text, scale, color):
    x = (W - text_width(text, scale)) // 2
    draw_text(x, y, text, scale, color)


def draw_centered_in(x, w, y, text, scale, color):
    tx = x + (w - text_width(text, scale)) // 2
    draw_text(tx, y, text, scale, color)


def draw_arrow(x0, y0, x1, y1, color):
    draw_line(x0, y0, x1, y1, color, 7)
    if x1 >= x0:
        head = [(x1, y1), (x1 - 22, y1 - 13), (x1 - 22, y1 + 13)]
    else:
        head = [(x1, y1), (x1 + 22, y1 - 13), (x1 + 22, y1 + 13)]
    fill_polygon(head, color)


def pictogram_trade(cx, top):
    tag = [
        (cx - 66, top + 14),
        (cx + 38, top + 14),
        (cx + 74, top + 50),
        (cx + 38, top + 86),
        (cx - 66, top + 86),
    ]
    fill_polygon(tag, LIGHT_YELLOW)
    polygon_outline(tag, NAVY, 5)
    circle_outline(cx - 42, top + 50, 10, NAVY, 4)
    draw_arrow(cx - 150, top + 50, cx - 92, top + 50, RED)
    draw_arrow(cx + 150, top + 50, cx + 92, top + 50, BLUE)


def pictogram_ukraine(cx, top):
    shield = [
        (cx - 56, top + 8),
        (cx + 56, top + 8),
        (cx + 56, top + 58),
        (cx, top + 108),
        (cx - 56, top + 58),
    ]
    fill_polygon(shield, LIGHT_BLUE)
    polygon_outline(shield, NAVY, 5)
    bolt = [
        (cx + 10, top + 24),
        (cx - 18, top + 68),
        (cx + 2, top + 68),
        (cx - 10, top + 98),
        (cx + 24, top + 56),
        (cx + 4, top + 56),
    ]
    fill_polygon(bolt, YELLOW)


def pictogram_north_korea(cx, top):
    body = [
        (cx, top + 4),
        (cx + 24, top + 46),
        (cx + 18, top + 88),
        (cx - 18, top + 88),
        (cx - 24, top + 46),
    ]
    fill_polygon(body, (226, 230, 234))
    polygon_outline(body, INK, 4)
    fill_circle(cx, top + 52, 9, BLUE)
    fill_polygon([(cx - 18, top + 68), (cx - 50, top + 100), (cx - 16, top + 100)], RED)
    fill_polygon([(cx + 18, top + 68), (cx + 50, top + 100), (cx + 16, top + 100)], RED)
    fill_polygon([(cx - 10, top + 92), (cx + 10, top + 92), (cx, top + 118)], ORANGE)
    fill_circle(cx + 64, top + 30, 6, NAVY)
    circle_outline(cx + 64, top + 30, 18, NAVY, 3)


def pictogram_egypt(cx, top):
    hull = [
        (cx - 98, top + 80),
        (cx + 98, top + 80),
        (cx + 72, top + 108),
        (cx - 72, top + 108),
    ]
    fill_polygon(hull, NAVY)
    fill_rect(cx - 72, top + 64, 144, 16, GRAY)
    fill_rect(cx + 36, top + 40, 30, 24, PAPER)
    rect_outline(cx + 36, top + 40, 30, 24, INK, 3)
    draw_line(cx - 52, top + 64, cx - 52, top + 30, INK, 4)
    flame = [
        (cx - 20, top + 64),
        (cx - 8, top + 24),
        (cx + 2, top + 46),
        (cx + 14, top + 14),
        (cx + 26, top + 64),
    ]
    fill_polygon(flame, ORANGE)
    inner = [
        (cx - 8, top + 64),
        (cx - 2, top + 40),
        (cx + 6, top + 52),
        (cx + 12, top + 64),
    ]
    fill_polygon(inner, YELLOW)
    draw_line(cx - 84, top + 120, cx - 40, top + 120, BLUE, 4)
    draw_line(cx - 16, top + 120, cx + 28, top + 120, BLUE, 4)
    draw_line(cx + 52, top + 120, cx + 84, top + 120, BLUE, 4)


def draw_pictogram(index, x, y, w):
    cx = x + w // 2
    top = y + 26
    if index == 0:
        pictogram_trade(cx, top)
    elif index == 1:
        pictogram_ukraine(cx, top)
    elif index == 2:
        pictogram_north_korea(cx, top)
    else:
        pictogram_egypt(cx, top)


def draw_panel(index, x, y, w, h, accent, lines):
    fill_rect(x, y, w, h, PAPER)
    rect_outline(x, y, w, h, INK, 3)
    fill_rect(x, y, w, 12, accent)
    draw_pictogram(index, x, y, w)
    fill_rect(x + 24, y + 158, w - 48, 3, INK)
    ty = y + 176
    for i, line in enumerate(lines):
        color = accent if i == 0 else INK
        draw_centered_in(x, w, ty, line, 4, color)
        ty += 40


def render():
    fill_rect(0, 0, W, H, CREAM)
    rect_outline(18, 18, W - 36, H - 36, INK, 4)
    draw_centered(44, "THE DAILY SUM", 9, INK)
    fill_rect(48, 118, W - 96, 4, INK)
    draw_centered(132, "THURSDAY 26 NOVEMBER 2026", 4, RED)
    fill_rect(48, 172, W - 96, 3, INK)

    panels = [
        (RED, ["US TARIFF PLAN", "CHINA AND EU", "PUSH BACK"]),
        (BLUE, ["KYIV WARNS OF", "RUSSIAN ENERGY", "STRIKE"]),
        (NAVY, ["NORTH KOREA", "ORDERS MORE", "NUCLEAR ARMS"]),
        (ORANGE, ["EGYPT TANKER", "FIRE KILLS", "AT LEAST 31"]),
    ]
    px = [48, 524]
    py = [196, 564]
    for idx, (accent, lines) in enumerate(panels):
        draw_panel(idx, px[idx % 2], py[idx // 2], 452, 344, accent, lines)

    draw_centered(934, "WORLD NEWS IN ONE PAGE", 4, INK)


def _chunk(kind, data):
    return (
        struct.pack(">I", len(data))
        + kind
        + data
        + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    )


def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(PIX[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + _chunk(b"IEND", b"")
    )


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    render()
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(png_bytes())


if __name__ == "__main__":
    main()
