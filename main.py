#!/usr/bin/env python3
"""THE WORLD -- front page for Thursday, 26 November 2026.

A deterministic, standard-library-only generator. It draws a newspaper
front page summing up the day's world news and writes it as a 1024x1024
PNG to /output/entry.png (or $MAKEFUN_OUTPUT_DIR). Running it twice
produces byte-identical output: no randomness, no clock, no network.
"""

import binascii
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (250, 246, 236)   # warm newsprint cream
INK = (22, 22, 22)        # near-black type
RED = (158, 27, 27)       # kicker / rules accent
BLUE = (31, 78, 121)      # sea and sidebar blue
GREY = (107, 107, 107)    # fine print
LIGHT = (238, 233, 220)   # panel tint
ORANGE = (214, 106, 24)   # flame
YELLOW = (232, 178, 32)   # containers
GREEN = (46, 110, 58)     # containers
TEAL = (36, 110, 110)     # containers

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits, "1" = ink. Drawn from scratch for this
# front page; capitals carry headlines, lower case carries body copy.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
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
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00000", "00100", "00000", "01100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "00100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}


def glyph(ch):
    return FONT.get(ch, FONT["?"])


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * w * h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def frame(self, x, y, w, h, color, t=1):
        self.hline(x, y, w, color, t)
        self.hline(x, y + h - t, w, color, t)
        self.vline(x, y, h, color, t)
        self.vline(x + w - t, y, h, color, t)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        """Filled triangle by scanline interpolation (deterministic)."""
        ys = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys
        for y in range(ay, cy + 1):
            if y < by:
                xa = ax + (bx - ax) * (y - ay) / max(1, by - ay)
                xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
            else:
                xa = bx + (cx - bx) * (y - by) / max(1, cy - by)
                xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
            lo, hi = sorted((int(xa), int(xb)))
            for x in range(lo, hi + 1):
                self.set(x, y, color)

    def circle(self, cx, cy, r, color):
        x, y, d = 0, r, 1 - r
        while x <= y:
            for sx, sy in ((x, y), (y, x), (-x, y), (-y, x),
                           (x, -y), (y, -x), (-x, -y), (-y, -x)):
                self.set(cx + sx, cy + sy, color)
            if d < 0:
                d += 2 * x + 3
            else:
                d += 2 * (x - y) + 5
                y -= 1
            x += 1

    def text(self, s, x, y, scale, color):
        cx = x
        for ch in s:
            g = glyph(ch)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx - x

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def center(self, s, y, scale, color, x0=0, x1=None):
        x1 = self.w if x1 is None else x1
        w = self.text_w(s, scale)
        self.text(s, x0 + (x1 - x0 - w) // 2, y, scale, color)

    def wrap(self, s, max_w, scale):
        """Greedy word wrap to lines that fit max_w pixels at scale."""
        lines, cur = [], ""
        for word in s.split(" "):
            trial = (cur + " " + word).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- PNG
def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    data = zlib.compress(bytes(raw), 9)

    def chunk(tag, payload):
        c = struct.pack(">I", len(payload)) + tag + payload
        return c + struct.pack(">I", binascii.crc32(tag + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", data) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- the page
MX = 36            # side margin
CW = W - 2 * MX    # content width


def draw_masthead(cv):
    cv.text("THURSDAY, 26 NOVEMBER 2026", MX, 24, 2, INK)
    right = "ONE DAY, ONE PICTURE"
    cv.text(right, W - MX - cv.text_w(right, 2), 24, 2, GREY)
    cv.hline(MX, 44, CW, INK, 2)
    cv.center("THE WORLD", 54, 12, INK)
    cv.center("THE DAY'S NEWS, IN ONE PAGE", 146, 2, GREY)
    cv.hline(MX, 166, CW, INK, 3)
    cv.hline(MX, 172, CW, INK, 1)


def draw_lead(cv):
    y = 186
    cv.text("TRADE WAR", MX, y, 2, RED)
    y = 206
    cv.text("TRUMP HITS 14 NATIONS", MX, y, 5, INK)
    cv.text("WITH SWEEPING NEW TARIFFS", MX, y + 43, 5, INK)
    y = 300
    for line in cv.wrap(
            "China, the EU, Japan, India and Indonesia among the targets "
            "as markets slide and allies weigh retaliation.",
            CW, 2):
        cv.text(line, MX, y, 2, INK)
        y += 16
    cv.hline(MX, 330, CW, INK, 1)

    # --- lead picture: container ship under a tariff chart
    ax, ay, aw, ah = MX, 342, 524, 228
    cv.frame(ax, ay, aw, ah, INK, 2)
    cv.rect(ax + 2, ay + 2, aw - 4, ah - 4, LIGHT)
    # sky + sea
    cv.rect(ax + 2, ay + 150, aw - 4, 76, BLUE)
    cv.rect(ax + 2, ay + 150, aw - 4, 3, (255, 255, 255))
    # rising tariff bars
    bars = [("2024", 26), ("2025", 44), ("NOW", 66)]
    bx = ax + 330
    for label, bh in bars:
        cv.rect(bx, ay + 140 - bh, 34, bh, RED if label == "NOW" else GREY)
        cv.text(label, bx - 2, ay + 146, 1, INK)
        bx += 52
    cv.text("TARIFFS, %", ax + 330, ay + 12, 2, INK)
    cv.text("14", ax + 336, ay + 34, 8, RED)
    cv.text("PARTNERS", ax + 336, ay + 96, 2, INK)
    # container ship
    sx, sy = ax + 30, ay + 118
    cv.rect(sx, sy + 26, 220, 16, INK)                    # hull
    cv.triangle(sx, sy + 26, sx + 220, sy + 26, sx + 200, sy + 42, INK)
    cv.rect(sx + 188, sy - 6, 26, 32, INK)                # bridge
    cv.rect(sx + 20, sy - 8, 8, 34, GREY)                 # funnel
    cols = [RED, YELLOW, GREEN, TEAL, RED, YELLOW]
    for i, c in enumerate(cols):
        cv.rect(sx + 24 + i * 30, sy - 2 - (i % 2) * 12, 28, 26, c)
        cv.frame(sx + 24 + i * 30, sy - 2 - (i % 2) * 12, 28, 26, INK, 1)
    cv.text("THE NEW TARIFFS HIT 14 PARTNERS",
            ax + 10, ay + ah - 22, 2, INK)

    # --- lead body, right of the picture
    bx, bw = 584, W - MX - 584
    y = 342
    paras = [
        "WASHINGTON - President Donald Trump on Thursday unveiled "
        "proposed tariffs on 14 trading partners, including China, the "
        "EU, Japan, South Korea, India and Indonesia.",
        "The White House said the duties would shield American industry. "
        "Partners warned of retaliation, and shares fell.",
        "The USTR said the tariff on Indian goods would be capped at 17% "
        "if a deal is reached, rising to 25% without one.",
    ]
    for p in paras:
        for line in cv.wrap(p, bw, 2):
            cv.text(line, bx, y, 2, INK)
            y += 16
        y += 8
    cv.hline(MX, 582, CW, INK, 1)


def draw_second_row(cv):
    y0 = 596
    # --- Cairo tanker fire
    x, w = MX, 464
    cv.text("CAIRO", x, y0, 2, RED)
    cv.text("TANKER FIRE KILLS", x, y0 + 20, 3, INK)
    cv.text("AT LEAST 31 IN CAIRO", x, y0 + 44, 3, INK)
    # flame pictogram
    fx, fy = x + w - 52, y0 + 2
    cv.triangle(fx, fy + 34, fx + 18, fy + 34, fx + 9, fy, ORANGE)
    cv.triangle(fx + 4, fy + 34, fx + 14, fy + 34, fx + 9, fy + 14, YELLOW)
    y = y0 + 76
    for line in cv.wrap(
            "A fuel tanker overturned and burst into flames on the "
            "capital's ring road, killing at least 31 and injuring 21, "
            "Egypt's health ministry said.",
            w, 2):
        cv.text(line, x, y, 2, INK)
        y += 16
    # --- Houthi strike / oil
    x = 524
    cv.text("RED SEA", x, y0, 2, RED)
    cv.text("HOUTHIS HIT SAUDI", x, y0 + 20, 3, INK)
    cv.text("REFINERY; OIL JUMPS", x, y0 + 44, 3, INK)
    # oil derrick pictogram
    dx, dy = x + w - 52, y0 + 2
    cv.triangle(dx, dy + 34, dx + 34, dy + 34, dx + 17, dy, INK)
    cv.rect(dx + 13, dy + 12, 8, 22, PAPER)
    y = y0 + 76
    for line in cv.wrap(
            "Yemen's Houthis said they struck Saudi ports and the Ras "
            "Tanura refinery. Crude prices rallied on fears of supply "
            "disruption.",
            w, 2):
        cv.text(line, x, y, 2, INK)
        y += 16
    cv.hline(MX, 752, CW, INK, 1)


def draw_third_row(cv):
    y0 = 766
    cols = [
        ("WASHINGTON", "US TELLS CITIZENS",
         "TO LEAVE IRAN",
         "Washington urged Americans to leave and warned of fast "
         "escalation."),
        ("SPACE", "FIRST PAKISTANI",
         "IN ORBIT",
         "Zeeshan Ali, the first foreign astronaut aboard China's "
         "Tiangong station."),
        ("TECHNOLOGY", "SPACEX CLEARED FOR",
         "A MILLION SATELLITES",
         "FCC clears SpaceX to launch a million satellites as orbital "
         "data centres."),
    ]
    cw = (CW - 48) // 3
    for i, (kick, h1, h2, body) in enumerate(cols):
        x = MX + i * (cw + 24)
        cv.text(kick, x, y0, 2, RED)
        cv.text(h1, x, y0 + 20, 2, INK)
        cv.text(h2, x, y0 + 36, 2, INK)
        y = y0 + 58
        for line in cv.wrap(body, cw, 2):
            cv.text(line, x, y, 2, INK)
            y += 16
        if i < 2:
            cv.vline(x + cw + 12, y0, 106, GREY, 1)
    cv.hline(MX, 882, CW, INK, 1)


def draw_briefs(cv):
    y0 = 896
    cv.text("IN BRIEF", MX, y0, 2, RED)
    briefs = [
        "UKRAINE HITS JETS AT RUSSIAN AIRBASE",
        "KIM VOWS WIDER NUCLEAR DEPLOYMENT",
        "SPAIN VOTES SUNDAY, RIGHT FAVOURED",
        "HUANG RETURNS AS NVIDIA CHIEF",
        "COLOMBIA FREES 76 HOSTAGES",
        "AUSTRALIA-SOLOMONS SECURITY PACT",
        "BANK OF KOREA LIFTS RATE TO 3.25%",
        "JUDGES: DROP NETANYAHU BRIBERY CASE",
    ]
    col_w = (CW - 24) // 2
    for i, b in enumerate(briefs):
        x = MX + (i % 2) * (col_w + 24)
        y = y0 + 20 + (i // 2) * 16
        cv.text("* " + b, x, y, 2, INK)
    cv.hline(MX, 984, CW, INK, 1)
    cv.center("THE WORLD - THURSDAY, 26 NOVEMBER 2026 - ONE DAY, ONE PICTURE",
              994, 2, GREY)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    draw_second_row(cv)
    draw_third_row(cv)
    draw_briefs(cv)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    size = write_png(build(), out_path)
    # Best-effort local copy beside this file; the grading sandbox mounts
    # the repository read-only, so a failure here must never stop the run.
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        write_png(build(), os.path.join(here, "entry.png"))
    except OSError:
        pass
    print("wrote %s (%d bytes)" % (out_path, size))


if __name__ == "__main__":
    main()
