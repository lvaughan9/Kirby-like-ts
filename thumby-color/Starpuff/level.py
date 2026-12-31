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
C_WATER = 4       # 4..7 are water; 5/6 push right/left, 7 pushes up
C_CUR_R = 5
C_CUR_L = 6
C_CUR_UP = 7
C_CONV_R = 8      # conveyor belts (solid)
C_CONV_L = 9
C_TOG_A = 10      # red switch block: solid while toggle == 0
C_TOG_B = 11      # blue switch block: solid while toggle == 1
C_CRUMBLE = 12    # breaks shortly after being stood on, then comes back
C_SWITCH = 13     # bump it from below (or shoot it) to flip the switch blocks

CRUMBLE_SHAKE = 24
CRUMBLE_BACK = 170


class Level:
    def __init__(self, path):
        with open(path, "rb") as f:
            if f.read(4) != b"SPL1":
                raise ValueError("bad level file")
            (self.w, self.h, self.world, flags, self.boss, self.music,
             self.sky, nt) = struct.unpack("<BBBBBBHB", f.read(9))
            self.is_boss = bool(flags & 1)
            self.tiles = [None]
            for _ in range(nt):
                buf = bytearray(512)
                f.readinto(buf)
                self.tiles.append(framebuf.FrameBuffer(buf, 16, 16, framebuf.RGB565))
            n = self.w * self.h
            self.map = f.read(n)
            self.coll = bytearray(f.read(n))
            ne = f.read(1)[0]
            self.ents = [struct.unpack("<BHHB", f.read(6)) for _ in range(ne)]
            nt = f.read(1)[0]
            self.texts = []
            for _ in range(nt):
                ln = f.read(1)[0]
                self.texts.append(f.read(ln).decode())
        self.pw = self.w * 16
        self.ph = self.h * 16
        # which collision codes are solid right now (switch blocks change it)
        self.S = bytearray(16)
        for c in (C_SOLID, C_CONV_R, C_CONV_L, C_TOG_A, C_CRUMBLE, C_SWITCH):
            self.S[c] = 1
        self.toggle_state = 0
        # cells drawn at run time: [px, py, code, index]
        self.dyn = []
        w = self.w
        for i in range(n):
            c = self.coll[i]
            if C_TOG_A <= c <= C_SWITCH:
                self.dyn.append((i % w * 16, i // w * 16, c, i))
        self.crumbling = {}   # cell index -> frames since stepped on

    def toggle(self):
        self.toggle_state ^= 1
        self.S[C_TOG_A] = 1 - self.toggle_state
        self.S[C_TOG_B] = self.toggle_state

    def crumble(self, tx, ty):
        if 0 <= tx < self.w and 0 <= ty < self.h:
            i = ty * self.w + tx
            if self.coll[i] == C_CRUMBLE and i not in self.crumbling:
                self.crumbling[i] = 0
                return True
        return False

    def update_crumbles(self, pbox):
        done = []
        for i, t in self.crumbling.items():
            t += 1
            self.crumbling[i] = t
            if t == CRUMBLE_SHAKE:
                self.coll[i] = C_EMPTY
            elif t >= CRUMBLE_BACK:
                x = i % self.w * 16
                y = i // self.w * 16
                if pbox[2] < x or pbox[0] > x + 15 or pbox[3] < y or pbox[1] > y + 15:
                    self.coll[i] = C_CRUMBLE
                    done.append(i)
                else:
                    self.crumbling[i] = t - 10
        for i in done:
            del self.crumbling[i]

    def water_at(self, px, py):
        """Water code (4..7) at a pixel, or 0."""
        v = self.cell(px >> 4, py >> 4)
        return v if C_WATER <= v <= C_CUR_UP else 0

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
        if ty >= self.h:
            return C_EMPTY          # pit below
        if ty < 0:
            # above the map: walls that reach the top row keep going up, so
            # nothing can be bypassed by flying over the top of the screen
            v = self.coll[tx]
            return v if self.S[v] else C_EMPTY
        return self.coll[ty * self.w + tx]

    def solid_col(self, tx, ty0, ty1):
        c = self.cell
        S = self.S
        for ty in range(ty0, ty1 + 1):
            if S[c(tx, ty)]:
                return True
        return False

    def solid_row(self, ty, tx0, tx1):
        c = self.cell
        S = self.S
        for tx in range(tx0, tx1 + 1):
            if S[c(tx, ty)]:
                return True
        return False

    def floor_row(self, ty, tx0, tx1, prev_bottom):
        """Solid ground, or a one-way plank we were above last frame."""
        c = self.cell
        S = self.S
        above = prev_bottom < (ty << 4)
        for tx in range(tx0, tx1 + 1):
            v = c(tx, ty)
            if S[v] or (v == C_ONEWAY and above):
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
        return self.S[self.cell(px >> 4, py >> 4)] == 1

    def box_solid(self, l, t, r, b):
        S = self.S
        c = self.cell
        for ty in range(t >> 4, (b >> 4) + 1):
            for tx in range(l >> 4, (r >> 4) + 1):
                if S[c(tx, ty)]:
                    return True
        return False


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
            elif (bot + 1) >> 4 != ty and lvl.floor_row(ty + 1, left >> 4, right >> 4, prev_bot):
                # feet resting exactly on top of the floor (sub-pixel position):
                # stay put and count as standing, so 'ground' doesn't flicker
                ny = (((ty + 1) << 4) - a.hh - a.oy) << 4
                a.vy = 0
                a.ground = True
        else:
            ty = top >> 4
            if top >= 0 and lvl.solid_row(ty, left >> 4, right >> 4):
                ny = (((ty + 1) << 4) - a.oy) << 4
                a.vy = 0
        a.y = ny
