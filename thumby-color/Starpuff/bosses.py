# The four bosses (new content for the port).  Each fight happens in a
# single-screen 128x128 arena.  Bosses can only be hurt by spat stars, so each
# one keeps providing something inhalable to fire back at it.
from actors import Body, Guy, Flame, Bird, Ember, Drop, Bolt, G, MAXFALL, overlap
from level import move
from wdata import KEY
import gfx

FLOOR = 112   # top of the arena floor (pixels)

# 64-step sine table, amplitude 64
SIN = (0, 6, 12, 19, 24, 30, 36, 41, 45, 49, 53, 56, 59, 61, 63, 64, 64, 64, 63, 61,
       59, 56, 53, 49, 45, 41, 36, 30, 24, 19, 12, 6, 0, -6, -12, -19, -24, -30, -36,
       -41, -45, -49, -53, -56, -59, -61, -63, -64, -64, -64, -63, -61, -59, -56, -53,
       -49, -45, -41, -36, -30, -24, -19, -12, -6)

NAMES = ("CAPT. GOGGLES", "FLAREBULB", "GALE OWL", "THUNDERHEAD")


class Boss(Body):
    max_hp = 6
    fw = 32

    def __init__(self, g, px, py):
        self.x = px << 4
        self.y = py << 4
        self.vx = 0
        self.vy = 0
        self.face = -1
        self.hp = self.max_hp
        self.alive = True
        self.flash = 0
        self.inv = 0
        self.dying = 0
        self.t = 0
        self.state = 0
        self.st = 0
        self.ground = False
        self.wall = 0
        self.anger = False
        self.name = NAMES[self.idx]

    def minions(self, g):
        n = 0
        for e in g.enemies:
            if e.inhalable:
                n += 1
        return n

    def hit(self, g):
        if self.inv or self.hp <= 0:
            return
        self.hp -= 1
        self.flash = 8
        self.inv = 16
        g.audio.sfx("bosshit")
        g.shake = 4
        g.rumble(3)
        if self.hp * 2 <= self.max_hp and not self.anger:
            self.anger = True
            # a healing berry drops in when the boss gets angry
            from actors import Item, E_BERRY
            g.items.append(Item(E_BERRY, 56, 24))
        if self.hp <= 0:
            self.dying = 1
            g.audio.sfx("bossdie")
            g.audio.stop()
            for e in g.enemies:
                e.alive = False

    def update(self, g):
        if self.flash:
            self.flash -= 1
        if self.inv:
            self.inv -= 1
        if self.dying:
            self.dying += 1
            if self.dying % 6 == 0:
                l, t, r, b = self.box()
                g.puff(l + (self.dying * 37) % (r - l + 1), t + (self.dying * 23) % (b - t + 1), gfx.WHITE)
                g.shake = 3
            if self.dying > 75:
                self.alive = False
                g.on_boss_defeated(self)
            return
        self.t += 1
        self.ai(g)
        p = g.player
        if not p.dead and overlap(self.box(), p.box()):
            p.hurt(g, self.cx())

    def ai(self, g):
        pass

    def frame(self, g):
        return ((g.t >> 3) & 1)

    def draw(self, fb, cx, cy, g):
        if self.dying and (self.dying & 2):
            return
        f = self.frame(g) * 2
        if self.face > 0:
            f += 1
        if self.flash and (self.flash & 2):
            f += 4
        fb.blit(g.bsheet[f], (self.x >> 4) - cx, (self.y >> 4) - cy, KEY)


class Goggles(Boss):
    """World 1: big walker.  Stomps after a leap and calls a helper down."""
    idx = 0
    max_hp = 6
    ox = 4
    oy = 12
    hw = 24
    hh = 28

    def ai(self, g):
        p = g.player
        self.st += 1
        toward = 1 if p.cx() > self.cx() else -1
        if self.state == 0:               # walk
            self.face = toward
            self.vx = (14 if self.anger else 9) * toward
            if self.st > (50 if self.anger else 75):
                self.state = 1
                self.st = 0
        elif self.state == 1:             # crouch (telegraph)
            self.vx = 0
            if self.st > 12:
                self.state = 2
                self.st = 0
                self.vy = -118
                self.vx = 22 * toward
        elif self.state == 2:             # in the air
            if self.ground and self.st > 2:
                g.shake = 8
                g.audio.sfx("stomp")
                g.rumble(5)
                if self.minions(g) < (2 if self.anger else 1):
                    x = 16 + ((g.t * 29) % 88)
                    g.enemies.append(Guy(x, -16))
                self.state = 3
                self.st = 0
                self.vx = 0
        elif self.state == 3:             # dazed after the stomp
            self.vx = 0
            if self.st > (20 if self.anger else 36):
                self.state = 0
                self.st = 0
        if self.t == 50 and self.minions(g) == 0:
            g.enemies.append(Guy(96, -16))
        self.vy += G
        if self.vy > MAXFALL:
            self.vy = MAXFALL
        move(self, g.level)


class Flarebulb(Boss):
    """World 2: hopping flame.  Spits embers that can be inhaled."""
    idx = 1
    max_hp = 7
    ox = 5
    oy = 14
    hw = 22
    hh = 26

    def ai(self, g):
        p = g.player
        self.st += 1
        toward = 1 if p.cx() > self.cx() else -1
        if self.state < 3:                # three hops
            if self.ground and self.vy >= 0:
                self.vx = 0
                if self.st > 10:
                    self.vy = -124
                    self.vx = (24 if self.anger else 18) * toward
                    self.face = toward
                    self.state += 1
                    self.st = 0
        elif self.state == 3:             # land, then telegraph
            if self.ground:
                self.vx = 0
                self.state = 4
                self.st = 0
        elif self.state == 4:
            if self.st in (8, 16) or (self.anger and self.st == 24):
                g.audio.sfx("spit")
                x = self.cx() - 4
                y = (self.y >> 4) + 14
                n = 3 if self.minions(g) < 4 else 1
                for i in range(n):
                    vx = (14 + i * 10) * self.face
                    g.enemies.append(Ember(x, y, vx, -56 - i * 16))
            if self.st > (30 if self.anger else 40):
                self.state = 0
                self.st = 0
        self.vy += G
        if self.vy > MAXFALL:
            self.vy = MAXFALL
        move(self, g.level)


class GaleOwl(Boss):
    """World 3: flies overhead, swoops at the player, sends small birds."""
    idx = 2
    max_hp = 8
    ox = 3
    oy = 12
    hw = 26
    hh = 24

    def __init__(self, g, px, py):
        Boss.__init__(self, g, px, py)
        self.tx = 0
        self.ty = 0
        self.home = 8

    def ai(self, g):
        p = g.player
        self.st += 1
        x = self.x >> 4
        y = self.y >> 4
        if self.state == 0:               # hover back and forth
            ph = (self.t >> 1) & 63
            tx = 48 + (SIN[ph] * 40 >> 6)
            ty = self.home + (SIN[(self.t * 3) & 63] >> 4)
            self.face = 1 if tx > x else -1
            self.x += max(-40, min(40, (tx - x) << 3))
            self.y += max(-24, min(24, (ty - y) << 3))
            if self.st % (50 if self.anger else 70) == 0 and self.minions(g) < 2:
                side = -16 if (g.t & 64) else 128
                g.enemies.append(Bird(side, 92, 14, 1 if side < 0 else -1))
            if self.st > (80 if self.anger else 110):
                self.state = 1
                self.st = 0
        elif self.state == 1:             # shiver (telegraph)
            self.x += 16 if (self.st & 2) else -16
            if self.st > 18:
                self.state = 2
                self.st = 0
                self.tx = p.cx() - 16
                self.ty = FLOOR - 36
        elif self.state == 2:             # swoop
            dx = self.tx - x
            dy = self.ty - y
            sp = 56 if self.anger else 44
            self.face = 1 if dx > 0 else -1
            if abs(dx) + abs(dy) < 4 or self.st > 45:
                self.state = 3
                self.st = 0
            else:
                d = abs(dx) + abs(dy)
                self.x += dx * sp // d
                self.y += dy * sp // d
        elif self.state == 3:             # climb back up
            self.y -= 32
            if (self.y >> 4) <= self.home:
                self.state = 0
                self.st = 0
        self.x = max(0, min((128 - 32) << 4, self.x))


class Thunderhead(Boss):
    """World 4 (final): storm cloud.  Rain, lightning and summoned helpers."""
    idx = 3
    max_hp = 10
    ox = 4
    oy = 6
    hw = 40
    hh = 22

    def frame(self, g):
        return 1 if self.anger else 0

    def ai(self, g):
        p = g.player
        self.st += 1
        ph = (self.t >> (0 if self.anger else 1)) & 63
        x = 40 + (SIN[ph] * 38 >> 6)
        self.x = x << 4
        self.y = (6 + (SIN[(self.t * 2) & 63] >> 5)) << 4
        self.face = -1
        if self.state == 0:               # rain
            if self.st % (6 if self.anger else 9) == 0:
                rx = x + 6 + ((self.st * 17) % 34)
                g.enemies.append(Drop(rx, (self.y >> 4) + 24, 44 if self.anger else 36))
            if self.st > 60:
                self.state = 1
                self.st = 0
        elif self.state == 1:             # lightning
            if self.st == 1:
                g.enemies.append(Bolt(p.cx(), 30, FLOOR, 26))
                if self.anger:
                    g.enemies.append(Bolt(min(124, max(4, 128 - p.cx())), 30, FLOOR, 34))
            if self.st > 50:
                self.state = 2
                self.st = 0
        elif self.state == 2:             # summon helpers to inhale
            if self.st == 1 and self.minions(g) < 2:
                k = (g.t >> 2) % 3
                if k == 0:
                    g.enemies.append(Guy(8 + (g.t % 100), -16))
                elif k == 1:
                    g.enemies.append(Flame(8 + ((g.t * 7) % 100), -16))
                else:
                    g.enemies.append(Bird(128, 90, 14))
            if self.st > 30:
                self.state = 0
                self.st = 0


BOSSES = (Goggles, Flarebulb, GaleOwl, Thunderhead)
