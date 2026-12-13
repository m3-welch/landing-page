"""Draws the pixel-art illustrations for the About page.

    python3 tools/pixelart.py            # writes about/img/*.png (96x72)
    python3 tools/pixelart.py --preview DIR  # also writes 6x previews to DIR

Each image is drawn on a small grid and saved at 1x; the page scales it
up with `image-rendering: pixelated`. Requires Pillow.
"""
import math
import os
import sys

from PIL import Image

W, H = 96, 72

PAL = {
    "K": "#0b0b10",  # outline / black
    "D": "#1d1b2a",  # darkest background
    "N": "#2a2540",  # navy
    "M": "#3e3560",  # muted purple
    "g": "#3b3b52",  # grey dark
    "G": "#6c6c80",  # grey
    "L": "#b5b5c4",  # grey light
    "W": "#f4f4f4",  # white
    "R": "#e43b44",  # red
    "r": "#a22633",  # red dark
    "O": "#feae34",  # orange / gold
    "o": "#c76b1f",  # orange dark
    "Y": "#fee761",  # yellow
    "E": "#63c74d",  # green
    "e": "#2f8a3c",  # green dark
    "B": "#0099db",  # blue
    "b": "#124e89",  # blue dark
    "C": "#2ce8f5",  # cyan
    "P": "#b55088",  # purple
    "p": "#f6757a",  # pink
    "T": "#8b5a3c",  # brown
    "x": "#5e1a22",  # oxblood (grip shadow)
    "t": "#5c3a26",  # brown dark
}


class Canvas:
    def __init__(self, fill="D"):
        self.px = [[fill] * W for _ in range(H)]

    # -- primitives -------------------------------------------------------
    def dot(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            self.px[y][x] = c

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.dot(i, j, c)

    def box(self, x, y, w, h, c, edge="K"):
        """Filled rect with a 1px outline."""
        self.rect(x, y, w, h, edge)
        self.rect(x + 1, y + 1, w - 2, h - 2, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            for t in range(thick):
                for u in range(thick):
                    self.dot(x0 + t, y0 + u, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.dot(x, y, c)

    def poly(self, pts, c):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            for x in range(int(min(xs)), int(max(xs)) + 1):
                if _inside(x + 0.5, y + 0.5, pts):
                    self.dot(x, y, c)

    def outline(self, inner, edge="K"):
        """Draw a 1px outline around every pixel of colour(s) `inner`."""
        hits = []
        for y in range(H):
            for x in range(W):
                if self.px[y][x] in inner:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < H and self.px[ny][nx] in inner:
                        hits.append((x, y))
                        break
        for x, y in hits:
            self.px[y][x] = edge

    def text(self, s, x, y, c):
        for ch in s:
            rows = FONT.get(ch, FONT[" "])
            for j, row in enumerate(rows):
                for i, bit in enumerate(row):
                    if bit == "#":
                        self.dot(x + i, y + j, c)
            x += len(rows[0]) + 1

    # -- backgrounds ------------------------------------------------------
    def bands(self, colours, y0=0, y1=H):
        """Vertical gradient of flat bands with a checker dither between them."""
        n = len(colours)
        span = (y1 - y0) / n
        for y in range(y0, y1):
            k = min(int((y - y0) / span), n - 1)
            frac = ((y - y0) - k * span) / span
            for x in range(W):
                c = colours[k]
                if k + 1 < n and frac > 0.75 and (x + y) % 2 == 0:
                    c = colours[k + 1]
                self.px[y][x] = c

    def save(self, path, preview=None):
        img = Image.new("RGB", (W, H))
        img.putdata([_rgb(PAL[c]) for row in self.px for c in row])
        img.save(path, optimize=True)
        if preview:
            img.resize((W * 6, H * 6), Image.NEAREST).save(preview)


def _inside(x, y, pts):
    inside = False
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


FONT = {
    " ": ["...", "...", "...", "...", "..."],
    "P": ["##.", "#.#", "##.", "#..", "#.."],
    "O": [".#.", "#.#", "#.#", "#.#", ".#."],
    "W": ["#...#", "#...#", "#.#.#", "#.#.#", ".#.#."],
    "!": ["#", "#", "#", ".", "#"],
    "<": ["..#", ".#.", "#..", ".#.", "..#"],
    ">": ["#..", ".#.", "..#", ".#.", "#.."],
    "/": ["..#", "..#", ".#.", "#..", "#.."],
    "_": ["...", "...", "...", "...", "###"],
}


def sparkle(cv, x, y, c="Y"):
    cv.dot(x, y, "W")
    for d in (1, 2):
        cv.dot(x + d, y, c)
        cv.dot(x - d, y, c)
        cv.dot(x, y + d, c)
        cv.dot(x, y - d, c)


# ---------------------------------------------------------------------------
# Scenes
# ---------------------------------------------------------------------------

def open_source():
    cv = Canvas()
    cv.bands(["D", "N", "M"], 0, 54)
    # desk
    cv.rect(0, 54, W, 18, "T")
    cv.rect(0, 54, W, 2, "O")
    cv.rect(0, 56, W, 1, "o")
    for x in range(0, W, 12):
        cv.rect(x, 60 + (x // 12) % 3 * 3, 6, 1, "t")

    # monitor
    cv.box(17, 6, 60, 44, "L")
    cv.rect(18, 7, 58, 1, "W")
    cv.box(21, 10, 52, 35, "K")
    cv.rect(22, 11, 50, 33, "D")
    cv.rect(44, 47, 2, 1, "E")  # power light
    cv.box(41, 49, 12, 5, "G")
    cv.box(33, 52, 28, 3, "L")

    # git graph: main line + a feature branch that merges back
    cv.rect(28, 14, 1, 27, "E")
    cv.line(28, 22, 35, 27, "O")
    cv.rect(35, 27, 1, 7, "O")
    cv.line(35, 34, 28, 39, "O")
    for y in (14, 22, 31, 39):
        cv.box(27, y - 1, 3, 3, "E", "W")
    cv.box(34, 29, 3, 3, "O", "W")

    # code lines
    lines = [(44, 6, "P"), (44, 12, "C"), (48, 9, "W"), (48, 14, "E"), (44, 4, "P"),
             (44, 10, "O"), (48, 16, "W"), (48, 7, "C"), (44, 3, "P")]
    for i, (x, w, c) in enumerate(lines):
        cv.rect(x, 14 + i * 3, w, 1, c)
    cv.rect(44, 41, 3, 1, "W")  # cursor

    # heart sticker on the bezel
    for (x, y) in ((70, 46), (72, 46), (69, 47), (70, 47), (71, 47), (72, 47), (73, 47),
                   (70, 48), (71, 48), (72, 48), (71, 49)):
        cv.dot(x, y, "R")

    # mug with steam
    cv.box(80, 45, 9, 10, "R")
    cv.rect(81, 46, 7, 1, "p")
    cv.rect(89, 47, 2, 1, "K")
    cv.rect(90, 48, 1, 4, "K")
    cv.rect(89, 51, 2, 1, "K")
    for (x, y) in ((82, 42), (83, 41), (82, 40), (86, 41), (85, 40), (86, 39)):
        cv.dot(x, y, "L")

    # "</>" sticky note
    cv.box(1, 30, 15, 11, "Y")
    cv.rect(2, 31, 13, 1, "O")
    cv.text("</>", 3, 33, "K")
    return cv


def ai_dev():
    cv = Canvas()
    cv.bands(["D", "N", "M", "P"], 0, 56)
    cv.rect(0, 56, W, 16, "g")
    cv.rect(0, 56, W, 1, "L")
    cv.rect(0, 57, W, 1, "G")

    # laptop
    cv.box(12, 18, 46, 34, "G")
    cv.box(15, 21, 40, 28, "K")
    cv.rect(16, 22, 38, 26, "D")
    cv.poly([(8, 52), (62, 52), (66, 58), (4, 58)], "K")
    cv.poly([(9, 53), (61, 53), (64, 57), (6, 57)], "L")
    cv.rect(28, 55, 14, 1, "G")  # trackpad
    # terminal on screen
    cv.text(">", 18, 24, "E")
    cv.rect(23, 26, 14, 1, "W")
    cv.rect(18, 31, 22, 1, "C")
    cv.rect(18, 34, 28, 1, "C")
    cv.rect(18, 37, 16, 1, "C")
    cv.text(">", 18, 41, "E")
    cv.rect(23, 42, 3, 3, "W")  # block cursor

    # robot
    cv.rect(75, 9, 1, 7, "G")
    cv.disc(75, 8, 2, "R")
    cv.dot(74, 7, "p")
    cv.box(63, 15, 25, 20, "L")
    cv.rect(64, 16, 23, 1, "W")
    cv.box(66, 19, 19, 12, "b")
    cv.rect(69, 22, 4, 4, "C")
    cv.rect(78, 22, 4, 4, "C")
    cv.dot(69, 22, "W")
    cv.dot(78, 22, "W")
    cv.rect(71, 28, 9, 1, "C")
    cv.rect(61, 22, 2, 6, "G")  # ear bolts
    cv.rect(88, 22, 2, 6, "G")
    cv.box(72, 35, 7, 3, "G")  # neck
    cv.box(64, 37, 23, 19, "G")
    cv.rect(65, 38, 21, 1, "L")
    cv.box(68, 41, 15, 9, "g")
    cv.rect(70, 43, 2, 2, "E")
    cv.rect(74, 43, 2, 2, "O")
    cv.rect(78, 43, 2, 2, "R")
    cv.rect(70, 47, 10, 1, "C")
    # arm reaching for the keyboard
    cv.line(64, 42, 57, 50, "K", 3)
    cv.line(65, 42, 58, 50, "L", 2)
    cv.box(54, 49, 6, 4, "G")

    sparkle(cv, 8, 8)
    sparkle(cv, 52, 9, "C")
    sparkle(cv, 91, 4, "P")
    cv.dot(35, 6, "Y")
    cv.dot(24, 12, "C")
    cv.dot(88, 40, "Y")
    return cv


def _feder(cv, pommel, direction, length=90):
    """A feder (HEMA training longsword), modelled on Morgan's: flared steel
    pommel, oxblood leather grip with risers, a long guard curving toward
    the blade with flared ends, a wide schilt narrowing to a long flat
    blade, and a flared, rounded blunt tip.

    Drawn by sampling each pixel in the sword's own frame:
    d = distance along the sword from the pommel end, s = sideways offset.
    """
    px, py = pommel
    ux, uy = direction
    n = math.hypot(ux, uy)
    ux, uy = ux / n, uy / n
    vx, vy = -uy, ux

    GRIP0, GRIP1, GUARD, BLADE = 5, 23, 24.5, 27

    def blade_hw(d):
        if d < 30:                      # schilt: wider shoulder by the guard
            return 2.3
        if d < 40:                      # quick taper...
            return 2.3 - (d - 30) / 10 * 1.0
        if d < length - 5:              # ...into the long flat blade
            return 1.3
        return 1.3 + (d - (length - 5)) / 5 * 1.0   # flared tip

    def part(x, y):
        d = (x - px) * ux + (y - py) * uy
        s = (x - px) * vx + (y - py) * vy
        # cross-guard: curves toward the blade, ends flare out
        if abs(s) <= 12:
            centre = GUARD + 0.012 * s * s
            half = 1.0 + (0.5 if abs(s) > 10 else 0)
            if abs(d - centre) <= half:
                return "W" if d < centre - 0.3 else ("L" if d < centre + 0.4 else "G")
        if 0 <= d < GRIP0:              # cone pommel, widest at the end
            hw = 3.4 - d / GRIP0 * 2.0
            if abs(s) <= hw:
                return "W" if s < -hw / 3 else ("L" if s < hw / 3 else "G")
        elif GRIP0 <= d < GRIP1:        # leather grip with risers
            hw = 1.5 if d < 12 else 2.0
            if d < 6.5 or 11.5 <= d < 13 or d >= GRIP1 - 1.5:
                hw += 0.4
                if abs(s) <= hw:
                    return "x"
            if abs(s) <= hw:
                return "R" if s < -0.9 else ("r" if s < 0.7 else "x")
        elif BLADE - 1 <= d <= length:   # blade
            hw = blade_hw(d)
            if abs(s) <= hw:
                if d > length - 1 and abs(s) > hw - 1:   # round the tip
                    return None
                return "W" if s < -hw / 2.5 else ("L" if s < hw / 2.5 else "G")
        return None

    pixels = {}
    for y in range(H):
        for x in range(W):
            c = part(x + 0.5, y + 0.5)
            if c:
                pixels[(x, y)] = c
    # outline, then fill, so a second sword drawn later sits cleanly on top
    for (x, y) in pixels:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in pixels:
                cv.dot(x + dx, y + dy, "K")
    for (x, y), c in pixels.items():
        cv.dot(x, y, c)


def hema():
    cv = Canvas()
    cv.bands(["D", "r", "R", "O"], 0, 72)
    # dithered spotlight behind the swords
    for r, c in ((30, "r"), (22, "R"), (14, "O")):
        for y in range(H):
            for x in range(W):
                if (x - 48) ** 2 + (y - 34) ** 2 <= r * r and (x + y) % 2 == 0:
                    cv.px[y][x] = c
    cv.rect(0, 64, W, 8, "t")
    cv.rect(0, 64, W, 1, "T")

    # two feders crossed, points up
    _feder(cv, (15, 69), (1, -1))
    _feder(cv, (81, 69), (-1, -1))
    sparkle(cv, 48, 34, "W")
    return cv


def comics_books():
    cv = Canvas()
    cv.bands(["N", "M"], 0, 52)
    # shelf of book spines along the top
    cv.rect(0, 20, W, 3, "T")
    cv.rect(0, 23, W, 1, "t")
    spines = "RBEOPbYreCRoEBPYrb"
    x = 2
    for i, c in enumerate(spines):
        w = 3 + (i * 7) % 3
        h = 11 + (i * 5) % 6
        if x + w > 58:  # leave room for the POW! burst
            break
        cv.box(x, 20 - h, w, h, c)
        cv.rect(x + 1, 20 - h + 3, w - 2, 1, "W" if i % 2 else "Y")
        x += w + (1 if i % 4 == 3 else 0)
    # table
    cv.rect(0, 52, W, 20, "T")
    cv.rect(0, 52, W, 2, "O")
    cv.rect(0, 54, W, 1, "o")

    # stack of books
    for (x, y, w, c) in ((6, 60, 40, "R"), (9, 54, 36, "B"), (5, 48, 38, "E"), (10, 42, 30, "O")):
        cv.box(x, y, w, 7, c)
        cv.rect(x + w - 6, y + 1, 5, 5, "W")
        cv.rect(x + w - 6, y + 2, 5, 1, "L")
        cv.rect(x + w - 6, y + 4, 5, 1, "L")
        cv.rect(x + 2, y + 3, 6, 1, "Y")

    # open comic
    cv.poly([(50, 30), (70, 33), (70, 64), (50, 61)], "K")
    cv.poly([(70, 33), (90, 30), (90, 61), (70, 64)], "K")
    cv.poly([(51, 31), (69, 34), (69, 62), (51, 60)], "W")
    cv.poly([(71, 34), (89, 31), (89, 60), (71, 62)], "W")
    panels = [
        ((53, 35, 7, 9), "B"), ((61, 36, 6, 8), "Y"), ((53, 46, 14, 12), "p"),
        ((73, 36, 14, 9), "E"), ((73, 47, 6, 11), "O"), ((81, 46, 6, 12), "C"),
    ]
    for (x, y, w, h), c in panels:
        cv.box(x, y, w, h, c)
    cv.disc(59, 51, 2, "W")   # a character in a panel
    cv.rect(58, 54, 3, 3, "R")
    cv.rect(70, 34, 1, 30, "G")  # spine

    # POW! burst
    pts = []
    for k in range(16):
        a = k * math.pi / 8
        r = 15 if k % 2 == 0 else 9
        pts.append((76 + r * math.cos(a) * 1.15, 18 + r * math.sin(a) * 0.8))
    cv.poly(pts, "Y")
    cv.outline({"Y"}, "o")
    cv.text("POW!", 64, 16, "R")
    return cv


def films_games():
    cv = Canvas("K")
    # screen showing a little platformer scene
    cv.box(6, 4, 84, 40, "L")
    cv.rect(9, 7, 78, 34, "C")
    for y in range(7, 41):
        for x in range(9, 87):
            if y < 18:
                cv.px[y][x] = "B" if not (y > 14 and (x + y) % 2) else "C"
    cv.disc(74, 15, 4, "Y")
    cv.poly([(9, 34), (24, 20), (38, 34)], "e")
    cv.poly([(30, 34), (48, 16), (66, 34)], "E")
    cv.poly([(42, 22), (48, 16), (54, 22)], "W")
    cv.rect(9, 34, 78, 7, "T")
    cv.rect(9, 34, 78, 2, "E")
    for x in range(56, 70, 4):  # floating blocks
        cv.box(x, 24, 4, 4, "O")
    cv.rect(60, 25, 2, 2, "Y")
    cv.box(22, 28, 4, 6, "R")  # hero
    cv.rect(23, 28, 2, 2, "p")
    # seats silhouette
    for x in range(0, W, 8):
        cv.disc(x + 4, 48, 4, "N")
    cv.rect(0, 48, W, 24, "N")
    cv.rect(0, 47, W, 1, "M")

    # gamepad
    cv.disc(17, 58, 8, "K")
    cv.disc(45, 58, 8, "K")
    cv.rect(17, 50, 28, 16, "K")
    cv.disc(17, 58, 7, "L")
    cv.disc(45, 58, 7, "L")
    cv.rect(17, 51, 28, 14, "L")
    cv.rect(18, 51, 26, 1, "W")
    cv.rect(12, 57, 9, 3, "K")   # d-pad
    cv.rect(15, 54, 3, 9, "K")
    cv.disc(44, 55, 1.6, "R")
    cv.disc(49, 59, 1.6, "B")
    cv.disc(40, 59, 1.6, "E")
    cv.disc(44, 63, 1.6, "Y")
    cv.rect(27, 58, 3, 1, "G")
    cv.rect(32, 58, 3, 1, "G")

    # clapperboard
    cv.box(60, 50, 30, 18, "g")
    for i, w in enumerate((18, 12, 22)):
        cv.rect(63, 54 + i * 4, w, 1, "W")
    top = [(60, 44), (89, 38), (90, 43), (61, 49)]
    cv.poly(top, "W")
    for y in range(36, 50):
        for x in range(60, 91):
            if cv.px[y][x] == "W" and _inside(x + 0.5, y + 0.5, top) and ((x + y * 0.5) // 4) % 2 == 0:
                cv.px[y][x] = "K"
    cv.outline({"W"}, "K")
    cv.rect(60, 48, 3, 3, "G")  # hinge
    sparkle(cv, 93, 30)
    return cv


SCENES = {
    "open-source": open_source,
    "ai-development": ai_dev,
    "hema": hema,
    "comics-books": comics_books,
    "films-games": films_games,
}

if __name__ == "__main__":
    root = os.path.join(os.path.dirname(__file__), "..", "about", "img")
    os.makedirs(root, exist_ok=True)
    preview = sys.argv[sys.argv.index("--preview") + 1] if "--preview" in sys.argv else None
    for name, fn in SCENES.items():
        fn().save(os.path.join(root, f"{name}.png"),
                  os.path.join(preview, f"pixel-{name}.png") if preview else None)
        print("wrote", name)
