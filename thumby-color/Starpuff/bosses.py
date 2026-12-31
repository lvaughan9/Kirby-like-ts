# The four bosses (new content for the port).  Each fight happens in a
# single-screen 128x128 arena.  Bosses can only be hurt by spat stars, so each
# one keeps providing something inhalable to fire back at it.
from actors import (Body, Guy, Flame, Bird, Ember, Drop, Bolt, Enemy, G, MAXFALL, overlap,
                    X_CLAW, X_BUBBLE, X_SAW, X_GEAR)
from level import move
from wdata import KEY
import gfx

FLOOR = 112   # top of the arena floor (pixels)

# 64-step sine table, amplitude 64
SIN = (0, 6, 12, 19, 24, 30, 36, 41, 45, 49, 53, 56, 59, 61, 63, 64, 64, 64, 63, 61,
       59, 56, 53, 49, 45, 41, 36, 30, 24, 19, 12, 6, 0, -6, -12, -19, -24, -30, -36,
       -41, -45, -49, -53, -56, -59, -61, -63, -64, -64, -64, -63, -61, -59, -56, -53,
       -49, -45, -41, -36, -30, -24, -19, -12, -6)

NAMES = ("CAPT. GOGGLES", "FLAREBULB", "GALE OWL", "THUNDERHEAD", "KING PINCHER", "GEARHEART")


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
            f += len(g.bsheet) >> 1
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


# ---------------------------------------------------------------------------
# Post-game bosses
class Claw:
    """King Pincher's thrown claw: flies out, slows, and comes back."""
    inhalable = False
    starkill = False
    sucked = False

    def __init__(self, boss, px, py, d, vy=0):
        self.boss = boss
        self.x = px << 4
        self.y = py << 4
        self.vx = 72 * d
        self.vy = vy
        self.d = d
        self.t = 0
        self.alive = True

    def box(self):
        x = self.x >> 4
        y = self.y >> 4
        return (x + 2, y + 2, x + 13, y + 12)

    def update(self, g):
        self.t += 1
        self.vx -= 3 * self.d
        self.x += self.vx
        self.y += self.vy
        if self.t > 24:
            b = self.boss
            ty = ((b.y >> 4) + 12) << 4
            self.y += (ty - self.y) >> 3
            self.vy = 0
            if self.t > 30 and overlap(self.box(), b.box()):
                self.alive = False
        x = self.x >> 4
        if (x < 0 and self.vx < 0) or (x > 112 and self.vx > 0):
            self.vx = 0             # hit the arena wall: it will swing back
        if self.t > 120:
            self.alive = False

    def kill(self, g):
        pass

    def draw(self, fb, cx, cy, g):
        f = X_CLAW + ((self.t >> 2) & 1) * 2 + (1 if self.d > 0 else 0)
        fb.blit(g.esheet[f], (self.x >> 4) - cx, (self.y >> 4) - cy, KEY)


class Bubble(Enemy):
    """Rising bubble blown by King Pincher.  Inhale it for ammo."""
    gravity = False
    ox = 3
    oy = 3
    hw = 10
    hh = 10

    def __init__(self, px, py, d):
        Enemy.__init__(self, px, py)
        self.vx = 10 * d
        self.vy = -8
        self.life = 260

    def ai(self, g):
        self.life -= 1
        self.vx = (self.vx * 7) >> 3 if self.t > 16 else self.vx
        self.x += (1 if (self.t >> 4) & 1 else -1) * 4
        if self.life <= 0 or (self.y >> 4) < -4:
            self.alive = False

    def draw(self, fb, cx, cy, g):
        if self.life < 30 and (self.life & 2):
            return
        fb.blit(g.esheet[X_BUBBLE], (self.x >> 4) - cx, (self.y >> 4) - cy, KEY)


class KingPincher(Boss):
    """World 5: guards with both claws raised - stars just clink off.
    Hit him while a claw is flying."""
    idx = 4
    max_hp = 8
    ox = 3
    oy = 8
    hw = 26
    hh = 22

    def __init__(self, g, px, py):
        Boss.__init__(self, g, px, py)
        self.claws = []

    def guarding(self):
        return not self.claws

    def frame(self, g):
        return (0 if self.guarding() else 2) + ((g.t >> 3) & 1)

    def hit(self, g):
        if self.guarding() and self.hp > 0:
            g.audio.sfx("clink")
            l, t, r, b = self.box()
            g.puff((l + r) >> 1, t + 6, gfx.WHITE, 3)
            return
        Boss.hit(self, g)

    def ai(self, g):
        p = g.player
        self.st += 1
        self.claws = [c for c in self.claws if c.alive]
        toward = 1 if p.cx() > self.cx() else -1
        if self.state == 0:               # scuttle sideways, blow bubbles
            self.face = toward
            want = p.cx() - 40 * toward
            d = want - self.cx()
            self.vx = 0 if abs(d) < 6 else (10 if d > 0 else -10) * (2 if self.anger else 1)
            if self.st % 40 == 20 and self.minions(g) < 3:
                g.audio.sfx("swim")
                g.enemies.append(Bubble(self.cx() - 8, (self.y >> 4) + 10, toward))
            if self.st > (70 if self.anger else 100):
                self.state = 1
                self.st = 0
        elif self.state == 1:             # wind up, then throw
            self.vx = 0
            if self.st == 14:
                g.audio.sfx("spit")
                y = (self.y >> 4) + 10
                c = Claw(self, self.cx() - 8, y, toward)
                self.claws.append(c)
                g.enemies.append(c)
                if self.anger:
                    c2 = Claw(self, self.cx() - 8, y - 4, toward, -10)
                    self.claws.append(c2)
                    g.enemies.append(c2)
            if self.st > 14 and not self.claws:
                self.state = 0
                self.st = 0
        self.vy += G
        if self.vy > MAXFALL:
            self.vy = MAXFALL
        move(self, g.level)


class Gear(Enemy):
    """Gearheart's spare gear: bounces, then rolls.  Inhale it for ammo."""
    ox = 2
    oy = 2
    hw = 12
    hh = 12

    def __init__(self, px, py, vx, vy):
        Enemy.__init__(self, px, py)
        self.vx = vx
        self.vy = vy
        self.life = 300
        self.bounces = 2

    def ai(self, g):
        self.life -= 1
        if self.ground:
            if self.bounces:
                self.bounces -= 1
                self.vy = -64 if self.bounces else -36
            else:
                self.vx = (self.vx * 7) // 8   # roll to a stop, away from the boss
        if self.wall:
            self.vx = -self.vx
        if self.life <= 0:
            self.alive = False

    def draw(self, fb, cx, cy, g):
        if self.life < 40 and (self.life & 2):
            return
        fb.blit(g.esheet[X_GEAR + ((g.t >> 2) & 1) * 2], (self.x >> 4) - cx, (self.y >> 4) - cy, KEY)


class FloorSaw(Enemy):
    """Gearheart (angry): a sawblade rolling along the floor.  Jump it."""
    inhalable = False
    starkill = False
    ox = 2
    oy = 2
    hw = 12
    hh = 14

    def __init__(self, px, py, d):
        Enemy.__init__(self, px, py)
        self.vx = 30 * d

    def ai(self, g):
        if self.wall or self.t > 150:
            self.alive = False
            g.puff(self.cx(), self.cy(), gfx.WHITE, 3)

    def draw(self, fb, cx, cy, g):
        fb.blit(g.esheet[X_SAW + ((g.t >> 1) & 1) * 2], (self.x >> 4) - cx, (self.y >> 4) - cy, KEY)


class Gearheart(Boss):
    """World 6 (true final): a wind-up clockwork knight.  Every stomp flips
    the red and blue switch blocks and scatters spare gears."""
    idx = 5
    max_hp = 10
    ox = 4
    oy = 6
    hw = 24
    hh = 33

    def frame(self, g):
        return (2 if self.state == 1 else 0) + ((g.t >> 2 if self.state == 1 else g.t >> 3) & 1)

    def ai(self, g):
        p = g.player
        self.st += 1
        toward = 1 if p.cx() > self.cx() else -1
        if self.state == 0:               # march
            self.face = toward
            self.vx = (16 if self.anger else 10) * toward
            if self.st > (50 if self.anger else 75):
                self.state = 1
                self.st = 0
        elif self.state == 1:             # wind up (telegraph)
            self.vx = 0
            if self.st > 22:
                self.state = 2
                self.st = 0
                self.vy = -118
                self.vx = 20 * toward
        elif self.state == 2:             # airborne -> stomp
            if self.ground and self.st > 2:
                g.shake = 10
                g.rumble(6)
                g.audio.sfx("stomp")
                g.toggle()
                x = self.cx() - 8
                y = (self.y >> 4) + 10
                if self.minions(g) < 2:
                    g.enemies.append(Gear(x, y, -36, -70))
                    g.enemies.append(Gear(x, y, 36, -70))
                if self.anger:
                    fy = FLOOR - 16
                    g.enemies.append(FloorSaw(x - 12, fy, -1))
                    g.enemies.append(FloorSaw(x + 12, fy, 1))
                self.state = 0
                self.st = 0
                self.vx = 0
        if self.t == 40 and self.minions(g) == 0:
            g.enemies.append(Gear(20, 40, 12, 0))
        self.vy += G
        if self.vy > MAXFALL:
            self.vy = MAXFALL
        move(self, g.level)


BOSSES = (Goggles, Flarebulb, GaleOwl, Thunderhead, KingPincher, Gearheart)
