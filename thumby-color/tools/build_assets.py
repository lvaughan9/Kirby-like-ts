#!/usr/bin/env python3
"""Build the Thumby Color assets for Starpuff.

Runs on desktop CPython with Pillow:   python3 tools/build_assets.py

Inputs
  ../public/kirby-like.png         original sprite sheet / tileset (JSLegend, MIT)
  ../public/level-1.json, -2.json  original Tiled maps
  tools/levels/*.txt               new levels (ASCII format, see levels/README.md)
  tools/art.py                     extra pixel art made for the port

Outputs (into Starpuff/)
  assets/common.bin   player, star, inhale effect (16x16, + flipped)
  assets/small.bin    8x8 items / HUD icons
  assets/eN.bin       enemies recoloured for world N (16x16, + flipped)
  assets/bN.bin       boss N frames (+ flipped + white flash)
  assets/cloud.bin    48x32 decorative cloud (title / map screens)
  assets/lWS.bin      level for world W stage S (pre-composited tiles)
  wdata.py            generated world / stage tables
  icon.bmp            launcher icon
and level previews into tools/preview/ (not shipped).
"""
import json
import os
import struct
import sys
from collections import deque

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PUBLIC = os.path.join(ROOT, "public")
GAME = os.path.abspath(os.path.join(HERE, "..", "Starpuff"))
ASSETS = os.path.join(GAME, "assets")
PREVIEW = os.path.join(HERE, "preview")

sys.path.insert(0, HERE)
import art  # noqa: E402
import art_w5  # noqa: E402
import art_w6  # noqa: E402

# --world 5,6 rebuilds only those worlds' enemy sheets and stages
ONLY = (set(int(a) - 1 for a in sys.argv[sys.argv.index("--world") + 1].split(","))
        if "--world" in sys.argv else set())

KEY = 0xF81F  # transparent key colour (magenta) - must never be produced by art
T = 16

# --------------------------------------------------------------------------
# Worlds
# --------------------------------------------------------------------------
B = art.BASE


def pal(L, P, R, D):
    return {B["L"]: L, B["P"]: P, B["R"]: R, B["D"]: D}


WORLDS = [
    dict(
        name="COTTON HILLS",
        sky=(247, 215, 219),
        tiles=pal(B["L"], B["P"], B["R"], B["D"]),
        enemy=pal(B["L"], B["P"], B["R"], B["D"]),
        boss=pal((255, 238, 204), (250, 172, 92), (222, 94, 44), (112, 32, 20)),
        ui=((142, 20, 56), (252, 146, 163)),
        stages=["PUFFY PATH", "PILLAR GATE", "BREEZY STEPS", "CAPT. GOGGLES"],
    ),
    dict(
        name="SUNSET DUNES",
        sky=(255, 232, 196),
        tiles=pal((255, 216, 172), (246, 166, 96), (222, 96, 52), (122, 42, 24)),
        enemy=pal((250, 228, 255), (200, 150, 232), (150, 80, 204), (70, 20, 104)),
        boss=pal((255, 250, 212), (255, 192, 60), (240, 100, 30), (120, 30, 10)),
        ui=((122, 42, 24), (246, 166, 96)),
        stages=["DUNE DRIFT", "SUNBAKED RUINS", "EMBER RIDGE", "FLAREBULB"],
    ),
    dict(
        name="STARLIT SPIRES",
        sky=(34, 30, 74),
        tiles=pal((58, 52, 112), (112, 104, 196), (236, 196, 92), (14, 10, 36)),
        enemy=pal((240, 240, 255), (170, 210, 255), (90, 140, 230), (20, 30, 90)),
        boss=pal((255, 250, 232), (250, 212, 124), (222, 140, 52), (92, 50, 20)),
        ui=((236, 196, 92), (112, 104, 196)),
        stages=["TWILIGHT TOWERS", "MOONBEAM BRIDGE", "STARFALL SPIRE", "GALE OWL"],
    ),
    dict(
        name="FROST PALACE",
        sky=(210, 238, 250),
        tiles=pal((232, 248, 255), (128, 196, 236), (68, 136, 216), (18, 48, 104)),
        enemy=pal((255, 240, 246), (246, 150, 190), (210, 70, 130), (90, 20, 60)),
        boss=pal((184, 184, 208), (124, 124, 160), (84, 84, 124), (36, 36, 60)),
        ui=((18, 48, 104), (128, 196, 236)),
        stages=["ICICLE WALK", "FROZEN FALLS", "CLOUD CITADEL", "THUNDERHEAD"],
    ),
    # ---- post-game worlds (unlocked after the Thunderhead ending)
    dict(
        name="BUBBLE REEF",
        sky=(196, 238, 244),
        tiles=pal((250, 238, 204), (226, 196, 134), (240, 118, 128), (52, 62, 104)),
        enemy=pal((255, 250, 236), (255, 168, 110), (232, 84, 76), (60, 28, 56)),
        boss=pal((255, 236, 220), (250, 150, 120), (226, 70, 62), (80, 20, 30)),
        ui=((52, 62, 104), (226, 196, 134)),
        water=(36, 116, 196),
        art=art_w5,
        stages=["SHALLOW SHOALS", "KELP CURRENTS", "SUNKEN GROTTO", "ABYSS DROP", "KING PINCHER"],
    ),
    dict(
        name="CLOCKWORK KEEP",
        sky=(88, 72, 70),
        tiles=pal((208, 188, 156), (150, 128, 108), (230, 180, 64), (36, 24, 28)),
        enemy=pal((244, 244, 240), (196, 204, 214), (232, 92, 60), (40, 40, 52)),
        boss=pal((250, 246, 236), (204, 176, 120), (220, 70, 50), (40, 30, 30)),
        ui=((36, 24, 28), (230, 180, 64)),
        art=art_w6,
        stages=["COG COURTYARD", "SWITCH STATION", "CRUMBLE CLOCK", "GEAR GAUNTLET", "GEARHEART"],
    ),
]

# Entity type ids (must match game code: actors.py)
E_PLAYER, E_FLAME, E_GUY, E_BIRDS, E_DOOR, E_SIGN, E_SHARD, E_BERRY, E_ONEUP, \
    E_MOVH, E_MOVV, E_HOPPER, E_WALKER, E_BOSS, E_PUFFER, E_JELLY, E_SAW, E_SPRING = range(18)

# collision codes (must match level.py)
C_EMPTY, C_SOLID, C_SPIKE, C_ONEWAY = 0, 1, 2, 3
C_WATER, C_CUR_R, C_CUR_L, C_CUR_UP = 4, 5, 6, 7
C_CONV_R, C_CONV_L, C_TOG_A, C_TOG_B, C_CRUMBLE, C_SWITCH = 8, 9, 10, 11, 12, 13
WATERS = (C_WATER, C_CUR_R, C_CUR_L, C_CUR_UP)
PASSABLE = (C_EMPTY, C_ONEWAY, C_SPIKE) + WATERS
SOLIDS = (C_SOLID, C_CONV_R, C_CONV_L, C_SWITCH)


# --------------------------------------------------------------------------
# Pixel helpers
# --------------------------------------------------------------------------
def rgb565(c):
    r, g, b = c[:3]
    return ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)


def img_to_565(img, key_transparent=True, bg=None):
    """RGBA image -> little-endian RGB565 bytes (transparent -> KEY or bg)."""
    out = bytearray()
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            c = px[x, y]
            if c[3] < 128:
                v = rgb565(bg) if bg is not None else KEY
            else:
                v = rgb565(c)
                if v == KEY:
                    raise ValueError("art uses the transparent key colour")
            out += struct.pack("<H", v)
    return bytes(out)


def recolor(img, mapping):
    img = img.copy()
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            c = px[x, y]
            if c[3] >= 128 and c[:3] in mapping:
                px[x, y] = mapping[c[:3]] + (255,)
    return img


def flash(img):
    img = img.copy()
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if px[x, y][3] >= 128:
                px[x, y] = (255, 255, 255, 255)
    return img


def from_rows(rows, colors=None):
    h = len(rows)
    w = len(rows[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    cmap = dict(art.FIXED)
    cmap.update(art.BASE)
    if colors:
        cmap.update(colors)
    for y, row in enumerate(rows):
        assert len(row) == w, (row, w)
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = cmap[ch] + (255,)
    return img


SHEET = Image.open(os.path.join(PUBLIC, "kirby-like.png")).convert("RGBA")


CUSTOM = []          # (rows, colors, mirrored) for tile ids >= 100
CUSTOM_ID = {}


def custom(world, name, mirror=False):
    """Tile id for a world's custom tile (art module TILES[name])."""
    key = (world["name"], name, mirror)
    if key not in CUSTOM_ID:
        mod = world["art"]
        CUSTOM.append((mod.TILES[name], getattr(mod, "COLORS", None), mirror))
        CUSTOM_ID[key] = 100 + len(CUSTOM) - 1
    return CUSTOM_ID[key]


def tile(i):
    if i == 90:
        return from_rows(art.SPIKES)
    if i >= 100:
        rows, colors, mirror = CUSTOM[i - 100]
        im = from_rows(rows, colors)
        return im.transpose(Image.FLIP_LEFT_RIGHT) if mirror else im
    c, r = i % 9, i // 9
    return SHEET.crop((c * T, r * T, c * T + T, r * T + T))


def write_sheet(path, frames, w, h, with_flip=True):
    """frames: list of RGBA images (w x h). Writes [count,w,h] + frames (and flips)."""
    data = bytearray()
    n = 0
    for f in frames:
        assert f.size == (w, h), (f.size, w, h)
        data += img_to_565(f)
        n += 1
        if with_flip:
            data += img_to_565(f.transpose(Image.FLIP_LEFT_RIGHT))
            n += 1
    with open(path, "wb") as fh:
        fh.write(struct.pack("<BBB", n, w, h))
        fh.write(data)
    return len(data) + 3


# --------------------------------------------------------------------------
# Sprites
# --------------------------------------------------------------------------
def build_sprites():
    sizes = {}
    # common: 0 idle 1 inhale 2 full 3..8 inhale fx 9 star  (each + flipped)
    frames = [tile(i) for i in range(10)]
    sizes["common"] = write_sheet(os.path.join(ASSETS, "common.bin"), frames, 16, 16)

    small = [from_rows(art.SMALL[k]) for k in art.SMALL_ORDER]
    sizes["small"] = write_sheet(os.path.join(ASSETS, "small.bin"), small, 8, 8, with_flip=False)

    # decorative cloud 48x32
    cloud = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    for j, t in enumerate([45, 46, 47, 54, 55, 56]):
        cloud.alpha_composite(tile(t), ((j % 3) * 16, (j // 3) * 16))
    clouds = [recolor(cloud, w["tiles"]) for w in WORLDS]
    sizes["cloud"] = write_sheet(os.path.join(ASSETS, "cloud.bin"), clouds, 48, 32, with_flip=False)

    for wi, w in enumerate(WORLDS):
        if ONLY and wi not in ONLY:
            continue
        # enemies: 0,1 flame  2,3 guy  4,5 bird  then planks 83..87, then
        # world-specific extras (each + flipped)
        mod = w.get("art")
        fr = []
        for slot, ids in (("flame", (36, 37)), ("guy", (18, 19)), ("bird", (27, 28))):
            if mod and slot in mod.ENEMY:
                fr += [recolor(from_rows(r, mod.COLORS), w["enemy"]) for r in mod.ENEMY[slot]]
            else:
                fr += [recolor(tile(i), w["enemy"]) for i in ids]
        fr += [recolor(tile(i), w["tiles"]) for i in (83, 84, 85, 86, 87)]
        if mod:
            fr += [recolor(from_rows(r, mod.COLORS), w["enemy"]) for r in mod.EXTRAS]
        sizes["e%d" % wi] = write_sheet(os.path.join(ASSETS, "e%d.bin" % wi), fr, 16, 16)

    crown = from_rows(art.CROWN)
    for bi, src in enumerate((18, 36, 27)):
        frames = []
        for k in (0, 1):
            base = recolor(tile(src + k), WORLDS[bi]["boss"]).resize((32, 32), Image.NEAREST)
            im = Image.new("RGBA", (32, 40), (0, 0, 0, 0))
            im.alpha_composite(base, (0, 8))
            im.alpha_composite(crown, (8, 2 if src != 27 else 4))
            frames.append(im)
        frames += [flash(f) for f in frames]
        sizes["b%d" % bi] = write_sheet(os.path.join(ASSETS, "b%d.bin" % bi), frames, 32, 40)

    # final boss: storm cloud 48x32 with face (calm / angry)
    storm = recolor(cloud, WORLDS[3]["boss"])
    frames = []
    for face in (art.CLOUD_FACE_CALM, art.CLOUD_FACE_ANGRY):
        im = storm.copy()
        rows = face + ["." * 48] * (32 - len(face))
        im.alpha_composite(from_rows(rows), (0, 0))
        frames.append(im)
    frames += [flash(f) for f in frames]
    sizes["b3"] = write_sheet(os.path.join(ASSETS, "b3.bin"), frames, 48, 32)

    # post-game bosses drawn for the port: frames, then white-flash frames
    for bi, wi in ((4, 4), (5, 5)):
        w = WORLDS[wi]
        bw, bh = w["art"].BOSS["size"]
        frames = [recolor(from_rows(r, w["art"].COLORS), w["boss"]) for r in w["art"].BOSS["frames"]]
        frames += [flash(f) for f in frames]
        sizes["b%d" % bi] = write_sheet(os.path.join(ASSETS, "b%d.bin" % bi), frames, bw, bh)
    return sizes, cloud


# --------------------------------------------------------------------------
# Levels
# --------------------------------------------------------------------------
class LevelSrc:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.bg = [[-1] * w for _ in range(h)]
        self.cl = [[-1] * w for _ in range(h)]
        self.fg = [[-1] * w for _ in range(h)]
        self.coll = [[C_EMPTY] * w for _ in range(h)]
        self.water = [[False] * w for _ in range(h)]
        self.ov = [[-1] * w for _ in range(h)]     # overlay tile drawn over water
        self.ents = []
        self.texts = []
        self.boss = None


def load_tiled(name, extra_ents=(), sign_texts=()):
    d = json.load(open(os.path.join(PUBLIC, name + ".json")))
    L = LevelSrc(d["width"], d["height"])
    for layer in d["layers"]:
        if layer["type"] == "tilelayer":
            dst = {"background": L.bg, "clouds": L.cl, "platforms": L.fg}[layer["name"]]
            for i, v in enumerate(layer["data"]):
                if v:
                    dst[i // L.w][i % L.w] = v - 1
        elif layer["name"] == "colliders":
            for o in layer["objects"]:
                x0, y0 = int(o["x"]) // T, int(o["y"]) // T
                x1, y1 = int(o["x"] + o["width"]) // T, int(o["y"] + o["height"]) // T
                if o["name"] == "exit":
                    L.ents.append((E_DOOR, x0 * T, y0 * T, 0))
                    continue
                for y in range(y0, min(y1, L.h)):
                    for x in range(x0, min(x1, L.w)):
                        L.coll[y][x] = C_SOLID
        elif layer["name"] == "spawnpoints":
            kinds = {"player": E_PLAYER, "flame": E_FLAME, "guy": E_GUY, "bird": E_BIRDS}
            for o in layer["objects"]:
                x = min(int(o["x"]), L.w * T - T)
                L.ents.append((kinds[o["name"]], x, int(o["y"]), 0))
    # signs in the original art (tile 70) get tutorial text
    si = 0
    for y in range(L.h):
        for x in range(L.w):
            if L.fg[y][x] == 70 and si < len(sign_texts):
                L.ents.append((E_SIGN, x * T, y * T, si))
                si += 1
    L.texts = list(sign_texts)
    # crop fully empty rows at the bottom (the camera would show sky below the ground)
    while L.h > 8:
        y = L.h - 1
        if any(L.bg[y][x] >= 0 or L.cl[y][x] >= 0 or L.fg[y][x] >= 0 or L.coll[y][x]
               for x in range(L.w)):
            break
        for grid in (L.bg, L.cl, L.fg, L.coll):
            grid.pop()
        L.h -= 1
    shard_i = 0
    for e in extra_ents:
        arg = e[3] if len(e) > 3 else 0
        if e[0] == E_SHARD:
            arg = shard_i          # each shard needs its own bit in the save
            shard_i += 1
        L.ents.append((e[0], e[1] * T, e[2] * T, arg))
    return L


def autotile_blocks(L, solid):
    w, h = L.w, L.h

    def S(x, y):
        if x < 0 or x >= w or y < 0 or y >= h:
            return True  # map edges count as solid so blocks run off-screen
        return solid[y][x]

    for y in range(h):
        for x in range(w):
            if not solid[y][x]:
                continue
            up, dn, lf, rt = S(x, y - 1), S(x, y + 1), S(x - 1, y), S(x + 1, y)
            if not up:
                t = 48 if (not lf and not rt) else 49 if not lf else 51 if not rt else 50
            elif not dn:
                t = 57 if (not lf and not rt) else 40 if not lf else 42 if not rt else 41
            else:
                t = 57 if (not lf and not rt) else 58 if not lf else 60 if not rt else 59
            L.fg[y][x] = t


def load_ascii(path, world):
    lines = open(path).read().splitlines()
    meta = {}
    rows = []
    for ln in lines:
        if ln.startswith("@"):
            k, _, v = ln[1:].partition(":")
            k = k.strip()
            v = v.strip()
            if k == "sign":
                meta.setdefault("signs", []).append(v)
            else:
                meta[k] = v
        elif ln.strip() == "" and not rows:
            continue
        elif ln.startswith(";"):
            continue
        else:
            rows.append(ln.rstrip("\n"))
    while rows and rows[-1].strip() == "":
        rows.pop()
    w = max(len(r) for r in rows)
    rows = [r.ljust(w, ".") for r in rows]
    h = len(rows)
    L = LevelSrc(w, h)
    L.texts = meta.get("signs", [])
    if "boss" in meta:
        L.boss = int(meta["boss"])
    solid = [[False] * w for _ in range(h)]
    sign_i = 0
    shard_i = 0
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            px, py = x * T, y * T
            if ch == "#":
                solid[y][x] = True
                L.coll[y][x] = C_SOLID
            elif ch == "^":
                L.fg[y][x] = 90
                L.coll[y][x] = C_SPIKE
            elif ch == '"':
                L.fg[y][x] = 39
            elif ch == "P":
                L.ents.append((E_PLAYER, px, py, 0))
            elif ch == "f":
                L.ents.append((E_FLAME, px, py, 0))
            elif ch == "g":
                L.ents.append((E_GUY, px, py, 0))
            elif ch == "w":
                L.ents.append((E_WALKER, px, py, 0))
            elif ch == "h":
                L.ents.append((E_HOPPER, px, py, 0))
            elif ch == "b":
                L.ents.append((E_BIRDS, px, py, 0))
            elif ch == "*":
                L.ents.append((E_SHARD, px, py, shard_i))
                shard_i += 1
            elif ch == "+":
                L.ents.append((E_BERRY, px, py, 0))
            elif ch == "1":
                L.ents.append((E_ONEUP, px, py, 0))
            elif ch in "M":
                L.ents.append((E_MOVH, px, py, int(meta.get("range", "3"))))
            elif ch in "V":
                L.ents.append((E_MOVV, px, py, int(meta.get("vrange", "3"))))
            elif ch == "S":
                L.fg[y][x] = 70
                L.ents.append((E_SIGN, px, py, sign_i))
                sign_i += 1
            elif ch == "D":
                for dx, t in ((-1, 66), (0, 67), (1, 68)):
                    if 0 <= x + dx < w and y > 0:
                        L.fg[y - 1][x + dx] = t
                for dx, t in ((-1, 75), (0, 76), (1, 77)):
                    if 0 <= x + dx < w:
                        L.fg[y][x + dx] = t
                L.ents.append((E_DOOR, px, py, 0))
            elif ch == "B":
                L.ents.append((E_BOSS, px, py, L.boss or 0))
            # ---- world 5/6 mechanics
            elif ch == "~":
                L.coll[y][x] = C_WATER
            elif ch == ">":
                L.coll[y][x] = C_CUR_R
                L.ov[y][x] = custom(world, "cur_r")
            elif ch == "<":
                L.coll[y][x] = C_CUR_L
                L.ov[y][x] = custom(world, "cur_r", True)
            elif ch == "!":
                L.coll[y][x] = C_CUR_UP
                L.ov[y][x] = custom(world, "cur_up")
            elif ch == "o":
                L.fg[y][x] = custom(world, "coral")
            elif ch == "u":
                L.ents.append((E_PUFFER, px, py, 0))
            elif ch == "j":
                L.ents.append((E_JELLY, px, py, 0))
            elif ch == "s":
                L.ents.append((E_SAW, px, py, 0))
            elif ch == "T":
                L.ents.append((E_SPRING, px, py, 0))
            elif ch in ")(":
                L.coll[y][x] = C_CONV_R if ch == ")" else C_CONV_L
                L.fg[y][x] = custom(world, "conveyor", ch == "(")
            elif ch == "x":
                L.coll[y][x] = C_TOG_A
            elif ch == "y":
                L.coll[y][x] = C_TOG_B
            elif ch == "X":
                L.coll[y][x] = C_SWITCH
            elif ch == "%":
                L.coll[y][x] = C_CRUMBLE
    # planks (one-way)
    for y, row in enumerate(rows):
        x = 0
        while x < w:
            if row[x] == "=":
                x0 = x
                while x < w and row[x] == "=":
                    L.coll[y][x] = C_ONEWAY
                    x += 1
                x1 = x - 1
                for xx in range(x0, x1 + 1):
                    L.fg[y][xx] = 84 if xx == x0 and x1 > x0 else 86 if xx == x1 and x1 > x0 else 85
                if x0 > 0 and L.fg[y][x0 - 1] < 0 and row[x0 - 1] != "#":
                    L.fg[y][x0 - 1] = 83
                if x1 + 1 < w and L.fg[y][x1 + 1] < 0 and row[x1 + 1] != "#":
                    L.fg[y][x1 + 1] = 87
            else:
                x += 1
    autotile_blocks(L, solid)
    # background decorations
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "c":
                for j, t in enumerate([45, 46, 47, 54, 55, 56]):
                    xx, yy = x + j % 3, y + j // 3
                    if xx < w and yy < h:
                        L.cl[yy][xx] = t
            elif ch == "k":
                L.bg[y][x] = custom(world, "kelp_top")
                yy = y + 1
                while yy < h and not solid[yy][x] and L.coll[yy][x] not in SOLIDS:
                    L.bg[yy][x] = custom(world, "kelp")
                    yy += 1
            elif ch == "G":
                for j, nm in enumerate(("gear_tl", "gear_tr", "gear_bl", "gear_br")):
                    xx, yy = x + j % 2, y + j // 2
                    if xx < w and yy < h:
                        L.bg[yy][xx] = custom(world, nm)
            elif ch == "i":
                L.bg[y][x] = 52
                yy = y + 1
                while yy < h and not solid[yy][x]:
                    L.bg[yy][x] = 61
                    yy += 1
            elif ch == "I":
                for dx, (a, b) in enumerate(((63, 72), (64, 73))):
                    if x + dx >= w:
                        continue
                    L.bg[y][x + dx] = a
                    yy = y + 1
                    first = True
                    while yy < h and not solid[yy][x + dx]:
                        L.bg[yy][x + dx] = b if first else 81 + dx
                        first = False
                        yy += 1
    # water: everything open below the @water row, plus explicit pockets
    wl = int(meta["water"]) if "water" in meta else h + 1
    for y in range(h):
        for x in range(w):
            if y >= wl and L.coll[y][x] == C_EMPTY:
                L.coll[y][x] = C_WATER
            if L.coll[y][x] in WATERS or (y >= wl and L.coll[y][x] == C_SPIKE):
                L.water[y][x] = True
    return L, meta


def water_tint(im, water, surface):
    im = im.copy()
    px = im.load()
    a = 0.45
    for yy in range(T):
        for xx in range(T):
            c = px[xx, yy]
            n = tuple(int(c[i] * (1 - a) + water[i] * a) for i in range(3))
            if surface and yy < 2:
                n = tuple(min(255, (v + 255 * 2) // 3) for v in n) if (xx + yy * 3) % 5 else n
            px[xx, yy] = n + (255,)
    return im


def composite_level(L, world):
    sky = world["sky"]
    tiles = []
    index = {}
    tmap = bytearray(L.w * L.h)
    for y in range(L.h):
        for x in range(L.w):
            stack = [L.bg[y][x], L.cl[y][x], L.fg[y][x]]
            wet = L.water[y][x]
            surface = wet and y > 0 and not L.water[y - 1][x] and L.coll[y - 1][x] not in SOLIDS
            if all(s < 0 for s in stack) and not wet:
                continue
            key = tuple(stack) + (wet, surface, L.ov[y][x])
            if key not in index:
                im = Image.new("RGBA", (T, T), sky + (255,))
                for s in stack:
                    if s >= 0:
                        im.alpha_composite(recolor(tile(s), world["tiles"]))
                if wet:
                    im = water_tint(im, world["water"], surface)
                    if L.ov[y][x] >= 0:
                        im.alpha_composite(recolor(tile(L.ov[y][x]), world["tiles"]))
                data = img_to_565(im)
                # identical pixels from a different stack share a tile
                found = None
                for i, d in enumerate(tiles):
                    if d == data:
                        found = i
                        break
                if found is None:
                    tiles.append(data)
                    found = len(tiles) - 1
                index[key] = found + 1
            tmap[y * L.w + x] = index[key]
    if len(tiles) > 255:
        raise ValueError("too many unique tiles (%d)" % len(tiles))
    return tiles, tmap


# Player reach while airborne, from the game's physics constants (actors.py):
# ground jump ~27 px, each of the 9 air jumps ~14 px  -> ~155 px (9.7 tiles) up,
# ~210 px across at constant height.  Use conservative limits.
AIR_UP = 7      # tiles climbed before the player must land again (measured: 8.2)
AIR_ACROSS = 9  # tiles moved sideways before the player must land again (measured: 10.4)
SPRING_UP = 7   # extra tiles of height a spring gives


def standable_cells(L):
    """Cells the player can stand in: above solid / plank, or on a moving plank's path."""
    stand = set()
    for y in range(L.h):
        for x in range(L.w):
            if L.coll[y][x] in PASSABLE + (C_TOG_A, C_TOG_B, C_CRUMBLE):
                below = L.coll[y + 1][x] if y + 1 < L.h else C_EMPTY
                if below in SOLIDS + (C_ONEWAY, C_TOG_A, C_TOG_B, C_CRUMBLE):
                    stand.add((x, y))
            if L.coll[y][x] in WATERS:
                stand.add((x, y))       # swimming: unlimited strokes
    for e in L.ents:
        if e[0] in (E_MOVH, E_MOVV):
            tx, ty, rng = e[1] // T, e[2] // T, e[3]
            for k in range(rng + 1):
                for dx in range(3):
                    if e[0] == E_MOVH:
                        stand.add((tx + k + dx, ty - 1))
                    else:
                        stand.add((tx + dx, ty - k - 1))
    return stand


def reachable(L, goal=None):
    """BFS over (cell, rows climbed, tiles across) with a limited air budget.
    Returns the reachable cells, or with `goal` the cell route to it."""
    stand = standable_cells(L)
    springs = set((e[1] // T, e[2] // T) for e in L.ents if e[0] == E_SPRING)
    px, py = [(e[1] // T, e[2] // T) for e in L.ents if e[0] == E_PLAYER][0]
    start = (px, py, 0, 0)
    seen = {start}
    prev = {start: None}
    cells = {(px, py)}
    q = deque([start])
    while q:
        cur = q.popleft()
        x, y, up, ac = cur
        if goal is not None and (x, y) == goal:
            path = []
            while cur is not None:
                path.append(cur[:2])
                cur = prev[cur]
            return path[::-1]
        if (x, y) in stand:
            up, ac = 0, 0
        if (x, y) in springs:
            up, ac = -SPRING_UP, 0
        for dx, dy in ((1, 0), (-1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < L.w and -1 <= ny < L.h):
                continue
            if L.coll[max(0, ny)][nx] not in PASSABLE + (C_TOG_A, C_TOG_B, C_CRUMBLE):
                continue
            nu = up + (1 if dy < 0 else 0)
            na = ac + (1 if dx else 0)
            if dy > 0:
                na = max(0, ac - 1)   # falling buys a little horizontal room
            if nu > AIR_UP or na > AIR_ACROSS:
                continue
            st = (nx, ny, nu, na)
            if st not in seen:
                seen.add(st)
                prev[st] = cur
                cells.add((nx, ny))
                q.append(st)
    return None if goal is not None else cells


def validate(L, name):
    """Sanity checks: one player, exit and shards reachable with a limited air budget."""
    players = [e for e in L.ents if e[0] == E_PLAYER]
    assert len(players) == 1, "%s: needs exactly one player start" % name
    doors = [e for e in L.ents if e[0] == E_DOOR]
    bosses = [e for e in L.ents if e[0] == E_BOSS]
    if L.boss is None:
        assert doors, "%s: needs an exit door" % name
    else:
        assert bosses, "%s: boss level without boss" % name
    px, py = players[0][1] // T, players[0][2] // T
    assert L.coll[py][px] in PASSABLE, "%s: player starts inside a wall" % name
    seen = reachable(L)
    for d in doors:
        assert (d[1] // T, d[2] // T) in seen, "%s: exit unreachable" % name
    for e in L.ents:
        if e[0] in (E_SHARD, E_BERRY, E_ONEUP):
            assert (e[1] // T, e[2] // T) in seen, "%s: item %d at %s unreachable" % (name, e[0], (e[1] // T, e[2] // T))
    shards = [e for e in L.ents if e[0] == E_SHARD]
    if L.boss is None:
        assert len(shards) == 3, "%s: needs exactly 3 shards (has %d)" % (name, len(shards))
        ids = sorted(e[3] for e in shards)
        assert ids == [0, 1, 2], "%s: shards must be numbered 0, 1, 2 (got %s)" % (name, ids)


def write_level(path, L, wi, si, music):
    world = WORLDS[wi]
    tiles, tmap = composite_level(L, world)
    coll = bytearray(L.w * L.h)
    for y in range(L.h):
        for x in range(L.w):
            coll[y * L.w + x] = L.coll[y][x]
    flags = 1 if L.boss is not None else 0
    with open(path, "wb") as fh:
        fh.write(b"SPL1")
        fh.write(struct.pack("<BBBBBBHB", L.w, L.h, wi, flags, L.boss or 0, music,
                             rgb565(world["sky"]), len(tiles)))
        for t in tiles:
            fh.write(t)
        fh.write(tmap)
        fh.write(coll)
        fh.write(struct.pack("<B", len(L.ents)))
        for e in L.ents:
            fh.write(struct.pack("<BHHB", e[0], e[1], e[2], e[3]))
        fh.write(struct.pack("<B", len(L.texts)))
        for t in L.texts:
            b = t.upper().encode("ascii")
            fh.write(struct.pack("<B", len(b)))
            fh.write(b)
    return os.path.getsize(path), len(tiles)


def preview(L, wi, path):
    world = WORLDS[wi]
    tiles, tmap = composite_level(L, world)
    img = Image.new("RGB", (L.w * T, L.h * T), world["sky"])
    for y in range(L.h):
        for x in range(L.w):
            t = tmap[y * L.w + x]
            if t:
                d = tiles[t - 1]
                im = Image.frombytes("RGB", (T, T), bytes(
                    b for i in range(0, len(d), 2) for b in (
                        ((struct.unpack_from("<H", d, i)[0] >> 11) & 31) << 3,
                        ((struct.unpack_from("<H", d, i)[0] >> 5) & 63) << 2,
                        (struct.unpack_from("<H", d, i)[0] & 31) << 3)))
                img.paste(im, (x * T, y * T))
    from PIL import ImageDraw
    dr = ImageDraw.Draw(img)
    names = {E_PLAYER: "P", E_FLAME: "f", E_GUY: "g", E_BIRDS: "b", E_DOOR: "D", E_SIGN: "S",
             E_SHARD: "*", E_BERRY: "+", E_ONEUP: "1", E_MOVH: "M", E_MOVV: "V",
             E_HOPPER: "h", E_WALKER: "w", E_BOSS: "B", E_PUFFER: "u", E_JELLY: "j",
             E_SAW: "s", E_SPRING: "T"}
    for e in L.ents:
        dr.rectangle((e[1], e[2], e[1] + 15, e[2] + 15), outline=(0, 160, 0))
        dr.text((e[1] + 4, e[2] + 2), names[e[0]], fill=(0, 100, 0))
    for y in range(L.h):
        for x in range(L.w):
            if L.coll[y][x] == C_SOLID:
                dr.rectangle((x * T, y * T, x * T + 15, y * T + 15), outline=(80, 80, 255))
            elif L.coll[y][x] == C_ONEWAY:
                dr.line((x * T, y * T, x * T + 15, y * T), fill=(0, 200, 255))
            elif L.coll[y][x] == C_SPIKE:
                dr.rectangle((x * T, y * T + 8, x * T + 15, y * T + 15), outline=(255, 0, 0))
            elif L.coll[y][x] in (C_TOG_A, C_TOG_B, C_CRUMBLE, C_SWITCH):
                col = {C_TOG_A: (230, 40, 40), C_TOG_B: (40, 80, 230), C_CRUMBLE: (150, 100, 60),
                       C_SWITCH: (255, 200, 0)}[L.coll[y][x]]
                dr.rectangle((x * T + 1, y * T + 1, x * T + 14, y * T + 14), outline=col, width=2)
    img.save(path)


# Extra content placed into the two original maps (tile coordinates)
ORIG1_EXTRA = [(E_SHARD, 8, 5), (E_SHARD, 13, 12), (E_SHARD, 25, 8), (E_BERRY, 22, 16)]
ORIG1_SIGNS = ["A: JUMP. PRESS|AGAIN IN AIR|TO FLOAT!"]
ORIG2_EXTRA = [(E_SHARD, 3, 8), (E_SHARD, 20, 15), (E_SHARD, 37, 9), (E_ONEUP, 44, 4),
               (E_SIGN, 2, 9, 0)]
ORIG2_SIGNS = ["HOLD B TO INHALE|PRESS B AGAIN|TO SPIT A STAR!"]


def stage_sources():
    """Yield (world, stage, LevelSrc, music) for all 16 stages."""
    for wi in range(len(WORLDS)):
        if ONLY and wi not in ONLY:
            continue
        n = len(WORLDS[wi]["stages"])
        for si in range(n):
            fn = os.path.join(HERE, "levels", "w%d-%d.txt" % (wi + 1, si + 1))
            if wi == 0 and si == 0:
                L = load_tiled("level-1", ORIG1_EXTRA, ORIG1_SIGNS)
            elif wi == 0 and si == 1:
                L = load_tiled("level-2", ORIG2_EXTRA, ORIG2_SIGNS)
                L.fg[9][2] = 70  # tutorial sign on the starting ledge
            elif os.path.exists(fn):
                L, _ = load_ascii(fn, WORLDS[wi])
            else:
                print("  (missing %s)" % fn)
                continue
            boss = si == n - 1
            music = (5, 5, 5, 5, 5, 12)[wi] if boss else (1, 2, 3, 4, 10, 11)[wi]
            yield wi, si, L, music


def write_bmp16(path, img):
    """16-bit RGB565 BMP (BITMAPV5 header, BI_BITFIELDS) as used by the engine."""
    w, h = img.size
    stride = (w * 2 + 3) & ~3
    pix = bytearray()
    px = img.load()
    for y in range(h - 1, -1, -1):
        row = bytearray()
        for x in range(w):
            row += struct.pack("<H", rgb565(px[x, y]))
        row += b"\0" * (stride - len(row))
        pix += row
    hdr_size = 124
    off = 14 + hdr_size
    fh = open(path, "wb")
    fh.write(b"BM" + struct.pack("<IHHI", off + len(pix), 0, 0, off))
    fh.write(struct.pack("<IiiHHIIiiII", hdr_size, w, h, 1, 16, 3, len(pix), 2835, 2835, 0, 0))
    fh.write(struct.pack("<IIII", 0xF800, 0x07E0, 0x001F, 0))
    fh.write(b"BGRs" + b"\0" * 36 + struct.pack("<III", 0, 0, 0))
    fh.write(struct.pack("<IIII", 4, 0, 0, 0))
    fh.write(pix)
    fh.close()


def build_icon():
    icon = Image.new("RGBA", (38, 38), (247, 215, 219, 255))
    star = tile(9).resize((16, 16), Image.NEAREST)
    hero = tile(0).resize((32, 32), Image.NEAREST)
    icon.alpha_composite(hero, (3, 5))
    icon.alpha_composite(recolor(star, {(252, 146, 163): (255, 214, 72),
                                        (247, 215, 219): (255, 246, 200)}), (22, 1))
    write_bmp16(os.path.join(GAME, "icon.bmp"), icon.convert("RGB"))
    icon.save(os.path.join(PREVIEW, "icon.png"))


def write_wdata():
    out = ["# Generated by tools/build_assets.py - do not edit by hand", ""]
    out.append("WORLDS = (")
    for w in WORLDS:
        t = w["tiles"]
        cols = [rgb565(w["sky"])] + [rgb565(t[B[k]]) for k in "LPRD"] + [rgb565(c) for c in w["ui"]]
        out.append("    (%r, (%s)," % (w["name"], ", ".join("0x%04X" % c for c in cols)))
        out.append("     (%s))," % ", ".join(repr(s) for s in w["stages"]))
    out.append(")")
    out.append("KEY = 0x%04X" % KEY)
    out.append("")
    open(os.path.join(GAME, "wdata.py"), "w").write("\n".join(out))


def main():
    os.makedirs(ASSETS, exist_ok=True)
    os.makedirs(PREVIEW, exist_ok=True)
    sizes, _ = build_sprites()
    total = sum(sizes.values())
    for k, v in sizes.items():
        print("  %-8s %6d bytes" % (k, v))
    count = 0
    failed = []
    for wi, si, L, music in stage_sources():
        name = "w%d-%d" % (wi + 1, si + 1)
        try:
            validate(L, name)
        except AssertionError as ex:
            print("  INVALID:", ex)
            failed.append(name)
        size, nt = write_level(os.path.join(ASSETS, "l%d%d.bin" % (wi, si)), L, wi, si, music)
        preview(L, wi, os.path.join(PREVIEW, name + ".png"))
        doors = [e for e in L.ents if e[0] == E_DOOR]
        if doors:
            r = reachable(L, (doors[0][1] // T, doors[0][2] // T))
            with open(os.path.join(PREVIEW, "route-%d%d.txt" % (wi, si)), "w") as fh:
                fh.write("\n".join("%d %d" % c for c in r))
        print("  %-8s %3dx%-3d tiles=%3d %6d bytes  ents=%d" % (name, L.w, L.h, nt, size, len(L.ents)))
        total += size
        count += 1
    build_icon()
    write_wdata()
    print("built %d stages, %d KB of assets" % (count, total // 1024))
    if failed:
        print("VALIDATION FAILED:", ", ".join(failed))
        sys.exit(1)


if __name__ == "__main__":
    main()
