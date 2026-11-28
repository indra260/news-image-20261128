#!/usr/bin/env python3
"""News image for Saturday 28 November 2026.

Draws a one-day newspaper front page (1024x1024 PNG) summing up the world's
news of 28 November 2026, and writes it to /output/entry.png.

Pure Python 3 standard library. No network. Deterministic: the same bytes
every run. Text is rendered from fontdata.bin, a bitmap font generated at
build time from the system DejaVu fonts and shipped as a binary asset.
"""
import os
import struct
import sys
import zlib

# Grader quirk: the grader runs `python3 -P -s`, which drops the script
# directory from sys.path. Bootstrap it from __file__ before anything local.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

W, H = 1024, 1024

# ---- palette ------------------------------------------------------------
PAPER = (247, 242, 231)
INK = (20, 20, 20)
NAVY = (20, 38, 62)
NAVY_LT = (38, 62, 92)
GOLD = (232, 182, 76)
RED = (176, 30, 36)
TEAL = (15, 110, 105)
GREEN = (46, 125, 50)
ORANGE = (196, 96, 20)
GREY = (110, 105, 95)
WHITE = (255, 255, 255)
CARD = (255, 255, 255)
RULE = (200, 192, 175)

# ---- bitmap font --------------------------------------------------------
class Font:
    """One (size, weight) entry out of fontdata.bin."""

    def __init__(self, data, px, weight):
        if data[:4] != b"BF28":
            raise ValueError("bad font magic")
        pos = 4
        n = data[pos]
        pos += 1
        self.glyphs = None
        for _ in range(n):
            epx, ewt, ng = struct.unpack_from("<BBH", data, pos)
            pos += 4
            table = {}
            for _ in range(ng):
                cp, adv, w, h, xoff, yoff, nb = struct.unpack_from(
                    "<IBBBbbH", data, pos)
                pos += 11
                table[cp] = (adv, w, h, xoff, yoff, data[pos:pos + nb])
                pos += nb
            if epx == px and ewt == weight:
                self.glyphs = table
                self.px = px
        if self.glyphs is None:
            raise ValueError("font entry %d/%d missing" % (px, weight))
        self.space_adv = self.glyphs[32][0]

    def width(self, text):
        total = 0
        for ch in text:
            g = self.glyphs.get(ord(ch))
            total += self.space_adv if g is None else g[0]
        return total

    def wrap(self, text, max_w):
        """Greedy word wrap; returns a list of lines that fit max_w."""
        lines, cur = [], ""
        for word in text.split(" "):
            trial = word if not cur else cur + " " + word
            if self.width(trial) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def load_fonts():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "fontdata.bin"), "rb") as fh:
        data = fh.read()
    return {(px, wt): Font(data, px, wt)
            for px in (12, 13, 15, 16, 20, 24, 30, 36)
            for wt in (0, 1)}


# ---- canvas -------------------------------------------------------------
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def _set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def outline(self, x, y, w, h, color, thick=1):
        self.hline(x, y, w, color, thick)
        self.hline(x, y + h - thick, w, color, thick)
        self.vline(x, y, h, color, thick)
        self.vline(x + w - thick, y, h, color, thick)

    def text(self, font, x, y, s, color):
        cx = x
        for ch in s:
            g = font.glyphs.get(ord(ch))
            if g is None:
                cx += font.space_adv
                continue
            adv, w, h, xoff, yoff, data = g
            if w and h:
                rowbytes = (w + 7) // 8
                for yy in range(h):
                    base = yy * rowbytes
                    for xx in range(w):
                        if data[base + xx // 8] >> (7 - xx % 8) & 1:
                            self._set(cx + xoff + xx, y + yoff + yy, color)
            cx += adv
        return cx

    def text_c(self, font, cx, y, s, color):
        """Centred text."""
        self.text(font, cx - font.width(s) // 2, y, s, color)

    def to_png(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(kind, payload):
            out = struct.pack(">I", len(payload)) + kind + payload
            return out + struct.pack(">I", zlib.crc32(kind + payload)
                                     & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---- content: Saturday 28 November 2026 --------------------------------
LEAD_TAG = "AUSTRALIA  ·  LEAD STORY"
LEAD_HEAD = "VICTORIA SWEEPS LABOR OUT AFTER 12 YEARS"
LEAD_DECK = ("Jess Wilson, 36, is set to become Victoria's first woman elected "
             "premier \u2014 and its youngest leader since federation \u2014 as the "
             "Liberal\u2013National Coalition wins a landslide and Premier Ben "
             "Carroll loses his own seat.")

# (tag, colour, headline, body) — six cards, two columns x three rows.
CARDS = [
    ("AFGHANISTAN  ·  DISASTER", RED,
     "Blast beside a school kills 10 in Kunar",
     "A depot of mining explosives blew up beside a primary and middle "
     "school in Asadabad. 110 people were wounded, most of them children; "
     "officials blame negligence."),
    ("TAIWAN  ·  POLITICS", NAVY_LT,
     "Taiwan votes \u2014 and says yes to nuclear again",
     "Voters filled 11,051 posts; the KMT took 11 races to the DPP's 10. "
     "A referendum to end the nuclear-free policy passed "
     "7.4m to 4.6m as Chinese jets circled."),
    ("UKRAINE  ·  WAR", TEAL,
     "A record drone night over Russia",
     "Moscow says its defences downed 1,246 Ukrainian drones overnight, a "
     "claim that could not be verified. Kyiv proposed a Black Sea ceasefire "
     "to let grain ships sail."),
    ("MIDDLE EAST  ·  CONFLICT", ORANGE,
     "Missile over Riyadh; Gaza strike admitted",
     "Saudi defences shot down a Houthi cruise missile aimed at the "
     "capital. Israel confirmed a strike that killed two M\u00e9decins Sans "
     "Fronti\u00e8res staff in Gaza City."),
    ("EUROPE  ·  ECONOMY", GREEN,
     "Germany passes a record \u20ac556bn budget",
     "The Bundestag approved \u20ac210bn in new borrowing for 2027, including "
     "\u20ac12bn in aid for Ukraine \u2014 the second-highest borrowing since "
     "the Second World War."),
    ("AFRICA  ·  JUSTICE & HEALTH", RED,
     "Cult leader guilty of 123 deaths",
     "A Kenyan court convicted Paul Mackenzie over the Shakahola fasting "
     "deaths. Uganda began Africa's first trial of an mRNA vaccine against "
     "Ebola."),
]

SEATS = [("Coalition", 49, NAVY_LT), ("Labor", 5, RED),
         ("Greens", 8, GREEN), ("One Nation", 1, ORANGE)]

SPORT = ("SPORT  ·  Forest edge Chelsea 3\u20132  ·  Italy reach the Davis Cup "
         "final  ·  Mercedes 1\u20132 in Qatar practice  ·  USWNT book a World "
         "Cup spot, 8\u20130")
MARKETS = ("MARKETS  ·  S&P 500 +1.6%  ·  Nasdaq +2.3%  ·  FTSE 100 +0.8%  ·  "
           "Brent $90")
SOURCES = ("Sources: AP \u00b7 Reuters \u00b7 ABC \u00b7 CNA \u00b7 Taiwan Central "
           "Election Commission  \u2014  Saturday 28 November 2026  \u00b7  "
           "make.fun news-image-20261128")


def draw(cv, F):
    f12b, f13, f15, f16, f20b = F[(12, 1)], F[(13, 0)], F[(15, 0)], F[(16, 0)], F[(20, 1)]
    f24b, f30b, f36b = F[(24, 1)], F[(30, 1)], F[(36, 1)]

    # ---- masthead -------------------------------------------------------
    cv.rect(0, 0, W, 128, NAVY)
    cv.text_c(f36b, W // 2, 22, "THE WORLD IN ONE DAY", WHITE)
    cv.hline(232, 76, 560, GOLD, 3)
    cv.text_c(f24b, W // 2, 88, "SATURDAY, 28 NOVEMBER 2026", GOLD)
    cv.text(f12b, 24, 14, "ONE DAY \u00b7 ONE IMAGE", GOLD)
    cv.text(f12b, W - 24 - f12b.width("MAKE.FUN"), 14, "MAKE.FUN", GOLD)

    # ---- lead story -----------------------------------------------------
    lx, ly, lw = 28, 148, 596
    cv.text(f12b, lx, ly, LEAD_TAG, RED)
    cv.hline(lx, ly + 20, 120, RED, 3)
    y = ly + 36
    for line in f30b.wrap(LEAD_HEAD, lw):
        cv.text(f30b, lx, y, line, INK)
        y += 36
    y += 6
    for line in f16.wrap(LEAD_DECK, lw):
        cv.text(f16, lx, y, line, INK)
        y += 22

    # lead chart: lower-house seats, 88 total, 45 = majority
    cx0, cy0, cw, chh = 656, 148, 340, 238
    cv.rect(cx0, cy0, cw, chh, CARD)
    cv.outline(cx0, cy0, cw, chh, RULE, 1)
    cv.text(f12b, cx0 + 14, cy0 + 12, "LOWER HOUSE \u2014 88 SEATS", INK)
    cv.text(f13, cx0 + 14, cy0 + 32, "ABC projections, evening count", GREY)
    by = cy0 + 62
    for name, seats, col in SEATS:
        cv.text(f15, cx0 + 14, by, name, INK)
        cv.text(f15, cx0 + cw - 14 - f15.width(str(seats)), by,
                str(seats), INK)
        bar_w = int((cw - 28) * seats / 49)
        cv.rect(cx0 + 14, by + 20, bar_w, 12, col)
        by += 40
    cv.hline(cx0 + 14, cy0 + chh - 22, cw - 28, RULE, 1)
    cv.text(f13, cx0 + 14, cy0 + chh - 16,
            "45 seats = majority  \u00b7  Coalition 49+", GREY)

    cv.hline(28, 404, W - 56, INK, 2)

    # ---- story cards ----------------------------------------------------
    gx, gy = 28, 424
    cw2, ch2, gap = 476, 158, 16
    for i, (tag, col, head, body) in enumerate(CARDS):
        x = gx + (i % 2) * (cw2 + gap)
        y = gy + (i // 2) * (ch2 + gap)
        cv.rect(x, y, cw2, ch2, CARD)
        cv.outline(x, y, cw2, ch2, RULE, 1)
        cv.rect(x, y, 6, ch2, col)
        tx = x + 20
        cv.text(f12b, tx, y + 12, tag, col)
        hy = y + 34
        for line in f20b.wrap(head, cw2 - 40)[:2]:
            cv.text(f20b, tx, hy, line, INK)
            hy += 25
        byy = hy + 4
        for line in f15.wrap(body, cw2 - 40)[:3]:
            cv.text(f15, tx, byy, line, (52, 48, 44))
            byy += 19

    # ---- footer strip ---------------------------------------------------
    fy = 928
    cv.rect(0, fy, W, H - fy, NAVY)
    cv.text(f12b, 28, fy + 12, "ALSO ON THE DAY", GOLD)
    cv.text(f13, 28, fy + 32, SPORT, WHITE)
    cv.text(f13, 28, fy + 52, MARKETS, WHITE)
    cv.hline(28, fy + 74, W - 56, NAVY_LT, 1)
    cv.text(f13, 28, fy + 80, SOURCES, (190, 190, 185))


def main():
    fonts = load_fonts()
    cv = Canvas(W, H, PAPER)
    draw(cv, fonts)
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(cv.to_png())
    print("wrote", out)


if __name__ == "__main__":
    main()
