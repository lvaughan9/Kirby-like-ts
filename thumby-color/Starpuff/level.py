# Level loading, rendering and tile collision.
# Level files are produced by tools/build_assets.py: every map cell refers to a
# pre-composited 16x16 tile (background + clouds + platforms already merged and
# recoloured for the world), so drawing is one opaque blit per visible cell.
import struct
import framebuf

C_EMPTY = 0
C_SOLID = 1
C_SPIKE = 2
C_ONEWAY = 3


class Level:
    def __init__(self, path):
        with open(path, "rb") as f:
            if f.read(4) != b"SPL1":
                raise ValueError("bad level file")
            (self.w, self.h, self.world, flags, self.boss, self.music,
             self.sky, nt) = struct.unpack("<BBBBBBHB", f.read(9))
            self.is_boss = bool(flags & 1)
            data = bytearray(nt * 512)
            f.readinto(data)
            mv = memoryview(data)
            self.tiles = [None] + [
                framebuf.FrameBuffer(mv[i * 512:(i + 1) * 512], 16, 16, framebuf.RGB565)
                for i in range(nt)]
            n = self.w * self.h
            self.map = f.read(n)
            self.coll = f.read(n)
            ne = f.read(1)[0]
            self.ents = [struct.unpack("<BHHB", f.read(6)) for _ in range(ne)]
            nt = f.read(1)[0]
            self.texts = []
            for _ in range(nt):
                ln = f.read(1)[0]
                self.texts.append(f.read(ln).decode())
        self.pw = self.w * 16
        self.ph = self.h * 16

    def draw(self, fb, cx, cy):
        fb.fill(self.sky)
        w, h = self.w, self.h
        m = self.map
        tiles = self.tiles
        blit = fb.blit
        tx0 = cx >> 4
        ty = cy >> 4
        y = -(cy & 15)
        ox = -(cx & 15)
        while y < 128 and ty < h:
            if ty >= 0:
                row = ty * w
                x = ox
                tx = tx0
                while x < 128 and tx < w:
                    if tx >= 0:
                        t = m[row + tx]
                        if t:
                            blit(tiles[t], x, y)
                    x += 16
                    tx += 1
            y += 16
            ty += 1

    # ------------------------------------------------------------ collision
    def cell(self, tx, ty):
        if tx < 0 or tx >= self.w:
            return C_SOLID          # side walls
        if ty < 0 or ty >= self.h:
            return C_EMPTY          # open sky above, pit below
        return self.coll[ty * self.w + tx]

    def solid_col(self, tx, ty0, ty1):
        c = self.cell
        for ty in range(ty0, ty1 + 1):
            if c(tx, ty) == C_SOLID:
                return True
        return False

    def solid_row(self, ty, tx0, tx1):
        c = self.cell
        for tx in range(tx0, tx1 + 1):
            if c(tx, ty) == C_SOLID:
                return True
        return False

    def floor_row(self, ty, tx0, tx1, prev_bottom):
        """Solid ground, or a one-way plank we were above last frame."""
        c = self.cell
        above = prev_bottom < (ty << 4)
        for tx in range(tx0, tx1 + 1):
            v = c(tx, ty)
            if v == C_SOLID or (v == C_ONEWAY and above):
                return True
        return False

    def spike_hit(self, l, t, r, b):
        """Does the pixel box touch the spiky (lower) half of a spike tile?"""
        c = self.cell
        for ty in range((t >> 4), (b >> 4) + 1):
            for tx in range(l >> 4, (r >> 4) + 1):
                if c(tx, ty) == C_SPIKE and b >= (ty << 4) + 9:
                    return True
        return False

    def solid_at(self, px, py):
        return self.cell(px >> 4, py >> 4) == C_SOLID


def move(a, lvl):
    """Move actor `a` by (vx, vy) in 1/16 px with tile collision.
    Actor fields: x, y (subpixels), vx, vy, ox, oy, hw, hh (hitbox in px).
    Sets a.ground and a.wall (-1/0/1)."""
    a.wall = 0
    if a.vx:
        nx = a.x + a.vx
        left = (nx >> 4) + a.ox
        right = left + a.hw - 1
        top = (a.y >> 4) + a.oy
        bot = top + a.hh - 1
        if a.vx > 0:
            tx = right >> 4
            if lvl.solid_col(tx, top >> 4, bot >> 4):
                nx = ((tx << 4) - a.hw - a.ox) << 4
                a.wall = 1
        else:
            tx = left >> 4
            if lvl.solid_col(tx, top >> 4, bot >> 4):
                nx = (((tx + 1) << 4) - a.ox) << 4
                a.wall = -1
        a.x = nx
    a.ground = False
    if a.vy:
        ny = a.y + a.vy
        left = (a.x >> 4) + a.ox
        right = left + a.hw - 1
        top = (ny >> 4) + a.oy
        bot = top + a.hh - 1
        if a.vy > 0:
            ty = bot >> 4
            prev_bot = (a.y >> 4) + a.oy + a.hh - 1
            if lvl.floor_row(ty, left >> 4, right >> 4, prev_bot):
                ny = ((ty << 4) - a.hh - a.oy) << 4
                a.vy = 0
                a.ground = True
        else:
            ty = top >> 4
            if top >= 0 and lvl.solid_row(ty, left >> 4, right >> 4):
                ny = (((ty + 1) << 4) - a.oy) << 4
                a.vy = 0
        a.y = ny
