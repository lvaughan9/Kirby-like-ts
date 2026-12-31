# Sprite sheet loading and small drawing helpers (MicroPython framebuf, RGB565)
import framebuf
from wdata import KEY

RGB565 = framebuf.RGB565


def rgb(r, g, b):
    return ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)


BLACK = 0
WHITE = 0xFFFF
DARK = rgb(40, 16, 32)
GOLD = rgb(255, 214, 72)
PINK = rgb(252, 146, 163)
LPINK = rgb(247, 215, 219)
RED = rgb(232, 75, 106)
MAROON = rgb(142, 20, 56)
GREY = rgb(112, 100, 120)
DGREY = rgb(60, 52, 66)
SKY = rgb(150, 200, 255)

# small.bin frame indices
S_SHARD, S_SHARD2, S_BERRY, S_ONEUP, S_HEART, S_HEART_E, S_CURSOR, S_LOCK, \
    S_CHECK, S_DROP, S_SPARK, S_SPARK2, S_SKULL, S_BOSS, S_SHARD_E = range(15)


def load_sheet(path):
    # one small buffer per frame: avoids needing a large contiguous block
    # on a fragmented heap
    out = []
    with open(path, "rb") as f:
        hdr = f.read(3)
        n, w, h = hdr[0], hdr[1], hdr[2]
        sz = w * h * 2
        for _ in range(n):
            buf = bytearray(sz)
            f.readinto(buf)
            out.append(framebuf.FrameBuffer(buf, w, h, RGB565))
    return out


def text_c(fb, s, y, c, w=128):
    fb.text(s, (w - len(s) * 8) // 2, y, c)


def text_sh(fb, s, x, y, c, sh=DARK):
    fb.text(s, x + 1, y + 1, sh)
    fb.text(s, x, y, c)


def text_csh(fb, s, y, c, sh=DARK):
    text_sh(fb, s, (128 - len(s) * 8) // 2, y, c, sh)


def text_ol(fb, s, x, y, c, ol=DARK):
    t = fb.text
    t(s, x - 1, y, ol)
    t(s, x + 1, y, ol)
    t(s, x, y - 1, ol)
    t(s, x, y + 1, ol)
    t(s, x, y, c)


def text_col(fb, s, y, c, ol=DARK):
    text_ol(fb, s, (128 - len(s) * 8) // 2, y, c, ol)


def panel(fb, x, y, w, h, bg, border=DARK, hi=WHITE):
    fb.fill_rect(x, y, w, h, bg)
    fb.rect(x, y, w, h, border)
    fb.hline(x + 1, y + 1, w - 2, hi)


def big_text(s, scale, color, outline):
    """Render s with the 8x8 font scaled up, with a 1px (scaled) outline.
    Returns (framebuf, w, h). Transparent pixels use KEY."""
    n = len(s)
    sw, sh = n * 8, 8
    src = framebuf.FrameBuffer(bytearray(sw * sh * 2), sw, sh, RGB565)
    src.fill(0)
    src.text(s, 0, 0, 1)
    w, h = (sw + 2) * scale, (sh + 2) * scale
    buf = bytearray(w * h * 2)
    out = framebuf.FrameBuffer(buf, w, h, RGB565)
    out.fill(KEY)
    lit = []
    for y in range(sh):
        for x in range(sw):
            if src.pixel(x, y):
                lit.append((x, y))
    fr = out.fill_rect
    for x, y in lit:
        fr(x * scale, y * scale, scale * 3, scale * 3, outline)
    for x, y in lit:
        fr((x + 1) * scale, (y + 1) * scale, scale, scale, color)
    # simple two-tone shading: lighter top half of each glyph row
    return out, w, h


def wrap(text, width=15):
    """Split text on '|' and wrap long lines to width characters."""
    out = []
    for part in text.split("|"):
        line = ""
        for word in part.split(" "):
            if not line:
                line = word
            elif len(line) + 1 + len(word) <= width:
                line += " " + word
            else:
                out.append(line)
                line = word
        out.append(line)
    return out
