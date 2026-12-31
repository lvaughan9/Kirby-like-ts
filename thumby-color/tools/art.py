"""Extra pixel art for the Thumby Color port (new art made for this port).

The original sprite sheet (public/kirby-like.png) is reused as-is; everything
here is additional art needed for menus, collectibles, hazards and bosses.

Legend:
  .  transparent
  L P R D   the four colours of the original sheet (recoloured per world)
  K W Y O G g r S B b C   fixed colours (see FIXED below)
"""

BASE = {
    "L": (247, 215, 219),
    "P": (252, 146, 163),
    "R": (232, 75, 106),
    "D": (142, 20, 56),
}

FIXED = {
    "K": (40, 16, 32),     # outline
    "W": (255, 255, 255),
    "Y": (255, 214, 72),   # gold
    "O": (240, 140, 40),   # orange
    "G": (96, 196, 96),    # green
    "g": (40, 120, 56),    # dark green
    "r": (224, 44, 68),    # red
    "S": (112, 100, 120),  # grey
    "B": (84, 156, 240),   # blue
    "b": (36, 72, 168),    # dark blue
    "C": (196, 240, 255),  # pale cyan
}

# 16x16 tile appended to the level tileset (index 90). Lower half only.
SPIKES = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "...DD.......DD..",
    "...DD.......DD..",
    "..DLRD.....DLRD.",
    "..DLRD.....DLRD.",
    ".DLLRRD...DLLRRD",
    ".DLLRRD...DLLRRD",
    "DLLLRRRD.DLLLRRR",
    "DDDDDDDDDDDDDDDD",
]

# 8x8 sprites (fixed colours unless noted)
SMALL = {
    "shard0": [
        "...KK...",
        "..KYYK..",
        "KKKYYKKK",
        "KYYWYYYK",
        ".KYYYYK.",
        ".KYYYYK.",
        "KYYKKYYK",
        "KKK..KKK",
    ],
    "shard1": [
        "...KK...",
        "..KWYK..",
        "KKKYYKKK",
        "KYYYYWYK",
        ".KYYYYK.",
        ".KYWYYK.",
        "KYYKKYYK",
        "KKK..KKK",
    ],
    "shard_empty": [
        "...KK...",
        "..KSSK..",
        "KKKSSKKK",
        "KSSSSSSK",
        ".KSSSSK.",
        ".KSSSSK.",
        "KSSKKSSK",
        "KKK..KKK",
    ],
    "berry": [
        "....gG..",
        "...gG...",
        ".KKKKK..",
        "KrWrrrK.",
        "KWrrrrK.",
        "KrrrrrK.",
        ".KrrrK..",
        "..KKK...",
    ],
    "oneup": [
        "..DDDD..",
        ".DPPPPD.",
        "DPPDPDPD",
        "DPPDPDPD",
        "DRPPPPRD",
        "DPPDDPPD",
        ".DPPPPD.",
        "..DDDD..",
    ],
    "heart": [
        ".KK.KK..",
        "KrrKrrK.",
        "KrWrrrK.",
        "KrrrrrK.",
        ".KrrrK..",
        "..KrK...",
        "...K....",
        "........",
    ],
    "heart_empty": [
        ".KK.KK..",
        "KSSKSSK.",
        "KSSSSSK.",
        "KSSSSSK.",
        ".KSSSK..",
        "..KSK...",
        "...K....",
        "........",
    ],
    "cursor": [
        "K.......",
        "KKK.....",
        "KYYK....",
        "KYYYKK..",
        "KYYYKK..",
        "KYYK....",
        "KKK.....",
        "K.......",
    ],
    "lock": [
        "..KKK...",
        ".KS.SK..",
        ".KS.SK..",
        "KKKKKKK.",
        "KYYYYYK.",
        "KYYKYYK.",
        "KYYYYYK.",
        "KKKKKKK.",
    ],
    "check": [
        "........",
        "......KK",
        ".....KGK",
        "KK..KGK.",
        "KGK.KGK.",
        ".KGKGK..",
        "..KGK...",
        "...K....",
    ],
    "drop": [
        "...K....",
        "...K....",
        "..KBK...",
        "..KBK...",
        ".KBCBK..",
        ".KBBBK..",
        "..KKK...",
        "........",
    ],
    "spark0": [
        "...KK...",
        "..KOOK..",
        ".KOYYOK.",
        "KOYWWYOK",
        "KOYWWYOK",
        ".KOYYOK.",
        "..KOOK..",
        "...KK...",
    ],
    "spark1": [
        "...KK...",
        "..KYYK..",
        ".KYOOYK.",
        "KYOWWOYK",
        "KYOWWOYK",
        ".KYOOYK.",
        "..KYYK..",
        "...KK...",
    ],
    "skull": [
        ".KKKKK..",
        "KWWWWWK.",
        "KWKWKWK.",
        "KWKWKWK.",
        "KWWWWWK.",
        ".KWKWK..",
        ".KKKKK..",
        "........",
    ],
    "boss_icon": [
        "K..KK..K",
        "KYKYYKYK",
        "KYYYYYYK",
        "KYrYYrYK",
        "KYYYYYYK",
        "KKKKKKKK",
        "........",
        "........",
    ],
}

SMALL_ORDER = [
    "shard0", "shard1", "berry", "oneup", "heart", "heart_empty", "cursor",
    "lock", "check", "drop", "spark0", "spark1", "skull", "boss_icon",
    "shard_empty",
]

CROWN = [
    "................",
    "..K....KK....K..",
    ".KYK..KYYK..KYK.",
    ".KYYK.KYYK.KYYK.",
    ".KYYYKYrYYKYYYK.",
    ".KYYYYYYYYYYYYK.",
    ".KKKKKKKKKKKKKK.",
    "................",
]

# Face drawn over the 48x32 storm-cloud boss (made from cloud tiles 45-47/54-56)
CLOUD_FACE_CALM = [
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "....................KK.......KK.................",
    "...................KWWK.....KWWK................",
    "...................KWKK.....KWKK................",
    "...................KWKK.....KWKK................",
    "....................KK.......KK.................",
    "................................................",
    "........................KKK.....................",
    ".......................K...K....................",
    "................................................",
]

CLOUD_FACE_ANGRY = [
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "..................K............K................",
    "...................KK........KK.................",
    "....................KK.......KK.................",
    "...................KWWK.....KWWK................",
    "...................KWKK.....KWKK................",
    "...................KWKK.....KWKK................",
    "....................KK.......KK.................",
    "................................................",
    ".......................KKKKK....................",
    "......................KrrrrrK...................",
    ".......................KKKKK....................",
]


# ---------------------------------------------------------------------------
# Tiny raster canvas for building larger / round sprites as ASCII rows.
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = [["."] * w for _ in range(h)]

    def px(self, x, y, ch):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = ch

    def ellipse(self, cx, cy, rx, ry, fill, edge=None):
        for y in range(self.h):
            for x in range(self.w):
                dx = (x + 0.5 - cx) / rx
                dy = (y + 0.5 - cy) / ry
                d = dx * dx + dy * dy
                if d <= 1.0:
                    inner_dx = (x + 0.5 - cx) / max(0.5, rx - 1)
                    inner_dy = (y + 0.5 - cy) / max(0.5, ry - 1)
                    on_edge = inner_dx * inner_dx + inner_dy * inner_dy > 1.0
                    self.g[y][x] = edge if (edge and on_edge) else fill

    def rect(self, x0, y0, x1, y1, fill, edge=None):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                e = edge and (x in (x0, x1) or y in (y0, y1))
                self.px(x, y, edge if e else fill)

    def line(self, x0, y0, x1, y1, ch):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            self.px(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), ch)

    def blit(self, rows, x0, y0):
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch != ".":
                    self.px(x0 + x, y0 + y, ch)

    def rows(self):
        return ["".join(r) for r in self.g]


def gear_rows(size, r_out, r_in, teeth, phase, body, edge, hole_r=0, hole=".", hi=None, sharp=False):
    """Rasterise a gear / saw blade into ASCII rows."""
    import math
    c = size / 2.0
    out = []
    for y in range(size):
        row = ""
        for x in range(size):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx) + phase
            if sharp:
                f = (a * teeth / (2 * math.pi)) % 1.0
                lim = r_in + (r_out - r_in) * (1 - f)
            else:
                lim = r_out if math.cos(a * teeth) > 0.2 else r_in
            if r < hole_r:
                row += hole
            elif r <= lim:
                if r > lim - 1.1 or r < hole_r + 1:
                    row += edge
                elif hi and dx + dy < -c * 0.5:
                    row += hi
                else:
                    row += body
            else:
                row += "."
        out.append(row)
    return out


def rot90(rows):
    """Rotate ASCII rows 90 degrees clockwise."""
    h = len(rows)
    return ["".join(rows[h - 1 - y][x] for y in range(h)) for x in range(len(rows[0]))]


def flip_rows(rows):
    return [r[::-1] for r in rows]
