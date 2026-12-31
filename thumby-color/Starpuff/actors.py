# Player, enemies, items and other level objects.
# Positions of physics actors are in 1/16 pixel units (x, y); everything else
# uses whole pixels.  Behaviour follows the original TypeScript game
# (src/entities.ts) with additions for the larger game.
from hal import UP, DOWN, LEFT, RIGHT, A, B
from level import move, C_CUR_R, C_CUR_L, C_CUR_UP, C_CONV_R, C_CONV_L, C_CRUMBLE, C_SWITCH
from wdata import KEY
import gfx

# entity type ids (match tools/build_assets.py)
E_PLAYER, E_FLAME, E_GUY, E_BIRDS, E_DOOR, E_SIGN, E_SHARD, E_BERRY, E_ONEUP, \
    E_MOVH, E_MOVV, E_HOPPER, E_WALKER, E_BOSS, E_PUFFER, E_JELLY, E_SAW, E_SPRING = range(18)

G = 9            # gravity  (1/16 px per frame^2)
MAXFALL = 64
WALK = 24
JUMP = 88
AIRJUMP = 64
MAX_JUMPS = 10   # original: k.doubleJump(10)
MAX_HP = 4
INV_FRAMES = 60
# underwater
SWIM = 44        # each A press is a stroke upward (unlimited)
G_WATER = 3
MAXSINK = 22
CURRENT = 12     # sideways push of a current (1/16 px per frame)
CONVEYOR = 12
SPRING = 180     # spring launch speed (~7 tiles)

# enemy sheet frame bases (each frame has a flipped twin at +1)
F_FLAME = 0
F_GUY = 4
F_BIRD = 8
F_PLANK = 12
# world-specific extra frames (enemy sheet index = 2 * frame)
X_PUFFBIG, X_JELLY, X_CLAW, X_BUBBLE = 22, 24, 28, 32           # world 5
X_SAW, X_SPRING, X_TOGA_ON, X_TOGA_OFF, X_TOGB_ON, X_TOGB_OFF, \
    X_CRUMBLE, X_SWITCH_A, X_SWITCH_B, X_GEAR = 22, 26, 30, 32, 34, 36, 38, 42, 44, 46  # world 6


def overlap(a, b):
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]


class Body:
    """Common physics actor."""
    ox = 2
    oy = 3
    hw = 12
    hh = 13

    def box(self):
        l = (self.x >> 4) + self.ox
        t = (self.y >> 4) + self.oy
        return (l, t, l + self.hw - 1, t + self.hh - 1)

    def cx(self):
        return (self.x >> 4) + self.ox + (self.hw >> 1)

    def cy(self):
        return (self.y >> 4) + self.oy + (self.hh >> 1)


# ---------------------------------------------------------------------------
class Player(Body):
    ox = 3
    oy = 4
    hw = 10
    hh = 12

    def __init__(self, px, py, hp=MAX_HP):
        self.x = px << 4
        self.y = py << 4
        self.vx = 0
        self.vy = 0
        self.face = 1
        self.hp = hp
        self.jumps = 0
        self.full = False
        self.inhaling = False
        self.inv = 0
        self.knock = 0
        self.spit_t = 0
        self.dead = False
        self.dt = 0
        self.ride = None
        self.ground = False
        self.wall = 0
        self.frozen = False
        self.wet = 0
        self.carry = 0

    def zone(self):
        """Inhale area in front of the mouth."""
        px = self.x >> 4
        py = self.y >> 4
        if self.face > 0:
            return (px + 12, py + 1, px + 44, py + 15)
        return (px - 28, py + 1, px + 3, py + 15)

    def update(self, g, held, pressed):
        if self.dead:
            self.dt += 1
            if self.dt > 12:
                self.vy = min(self.vy + 6, 64)
                self.y += self.vy
            return
        lvl = g.level
        if self.ride is not None:
            p = self.ride
            self.x += p.dx << 4
            self.y += p.dy << 4
        self.ride = None
        if self.frozen:
            held = 0
            pressed = 0
        # walking (instant, like the original's move())
        if self.knock > 0:
            self.knock -= 1
        else:
            spd = WALK // 2 if self.inhaling else WALK
            vx = 0
            if held & LEFT:
                vx = -spd
                self.face = -1
            elif held & RIGHT:
                vx = spd
                self.face = 1
            self.vx = vx
        self.wet = lvl.water_at(self.cx(), self.cy())
        if self.wet:
            self.vx = self.vx * 3 // 4
        self.vx += self.carry
        # jump / float (multi-jump, as in the original); swim strokes in water
        if pressed & A and self.wet:
            self.vy = -SWIM
            self.jumps = 0
            g.audio.sfx("swim")
        elif pressed & A:
            if self.ground:
                self.vy = -JUMP
                self.jumps = 1
                g.audio.sfx("jump")
            elif self.jumps < MAX_JUMPS:
                self.vy = -AIRJUMP
                self.jumps = max(self.jumps, 1) + 1
                g.audio.sfx("float")
        # inhale / spit / swallow
        if self.full:
            self.inhaling = False
            if pressed & B:
                self.spit(g)
            elif pressed & DOWN:
                self.full = False
                g.audio.sfx("catch")
        else:
            self.inhaling = bool(held & B) and self.knock == 0
            if self.inhaling and (g.t & 3) == 0:
                g.audio.sfx("inhale")
        if self.spit_t:
            self.spit_t -= 1
        # gravity + tile collision
        if self.wet:
            self.vy += G_WATER
            if self.vy > MAXSINK:
                self.vy = MAXSINK
            w = self.wet
            if w == C_CUR_R:
                self.vx += CURRENT
            elif w == C_CUR_L:
                self.vx -= CURRENT
            elif w == C_CUR_UP:
                self.vy = max(-40, self.vy - 7)
            if (g.t & 15) == 0:
                g.parts.append([self.cx() + 4 * self.face, (self.y >> 4) + 4, 0, -1, 16, gfx.WHITE])
        else:
            self.vy += G
            if self.vy > MAXFALL:
                self.vy = MAXFALL
        prev_feet = (self.y >> 4) + self.oy + self.hh
        rising = self.vy < 0
        move(self, lvl)
        if rising and self.vy == 0:
            # bumped a ceiling: switch blocks flip everything
            t = (self.y >> 4) + self.oy - 1
            if lvl.cell(self.cx() >> 4, t >> 4) == C_SWITCH:
                g.toggle()
        # moving platforms (one-way from above)
        if self.vy >= 0 and g.platforms:
            l, t, r, b = self.box()
            feet = b + 1
            for p in g.platforms:
                if r >= p.x and l < p.x + p.w and prev_feet <= p.y + 3 and feet >= p.y:
                    self.y = (p.y - self.oy - self.hh) << 4
                    self.vy = 0
                    self.ground = True
                    self.ride = p
                    break
        self.carry = 0
        if self.ground:
            self.jumps = 0
            l, t, r, b = self.box()
            fy = (b + 2) >> 4
            for fx in (l >> 4, r >> 4):
                v = lvl.cell(fx, fy)
                if v == C_CONV_R:
                    self.carry = CONVEYOR
                elif v == C_CONV_L:
                    self.carry = -CONVEYOR
                elif v == C_CRUMBLE and lvl.crumble(fx, fy):
                    g.audio.sfx("crumble")
        if self.y < -(24 << 4):
            self.y = -(24 << 4)
            if self.vy < 0:
                self.vy = 0
        # hazards
        l, t, r, b = self.box()
        if lvl.spike_hit(l, t, r, b):
            self.hurt(g, None)
        if t > lvl.ph + 8:
            self.hp = 0
            self.die(g)
        if self.inv:
            self.inv -= 1

    def spit(self, g):
        self.full = False
        self.spit_t = 8
        px = self.x >> 4
        g.stars.append(Star(px + (14 if self.face > 0 else -14), (self.y >> 4) + 2, self.face))
        g.audio.sfx("spit")

    def hurt(self, g, src_x):
        if self.inv or self.dead:
            return
        self.hp -= 1
        g.audio.sfx("hurt")
        g.rumble(6)
        if self.hp <= 0:
            self.die(g)
            return
        self.inv = INV_FRAMES
        self.knock = 8
        if src_x is None:
            d = -self.face
        else:
            d = 1 if self.cx() >= src_x else -1
        self.vx = 30 * d
        self.vy = -48
        self.inhaling = False

    def die(self, g):
        if self.dead:
            return
        self.dead = True
        self.dt = 0
        self.vy = -90
        self.inhaling = False
        self.full = False
        g.rumble(12)
        g.on_player_dead()

    def draw(self, fb, cx, cy, g):
        if self.inv and (self.inv & 2):
            return
        spr = g.common
        px = (self.x >> 4) - cx
        py = (self.y >> 4) - cy
        if self.dead:
            f = 1
        elif self.full:
            f = 2
        elif self.inhaling or self.spit_t:
            f = 1
        else:
            f = 0
        flip = 1 if self.face < 0 else 0
        fb.blit(spr[f * 2 + flip], px, py, KEY)
        if self.inhaling:
            e = 3 + ((g.t >> 1) % 6)
            fb.blit(spr[e * 2 + flip], px + 15 * self.face, py, KEY)


# ---------------------------------------------------------------------------
class Star:
    """Spat-out star projectile."""

    def __init__(self, px, py, face):
        self.x = px
        self.y = py
        self.vx = 5 * face
        self.face = face
        self.life = 34
        self.alive = True

    def box(self):
        return (self.x + 3, self.y + 3, self.x + 12, self.y + 12)

    def update(self, g):
        self.x += self.vx
        self.life -= 1
        lvl = g.level
        if lvl.cell((self.x + 8) >> 4, (self.y + 8) >> 4) == C_SWITCH:
            g.toggle()
        if self.life <= 0 or lvl.solid_at(self.x + 8, self.y + 8):
            self.alive = False
            g.puff(self.x + 8, self.y + 8, gfx.GOLD)
            return
        b = self.box()
        for e in g.enemies:
            if e.alive and e.starkill and overlap(b, e.box()):
                e.kill(g)
                self.alive = False
                return
        boss = g.boss
        if boss is not None and boss.alive and boss.hp > 0 and overlap(b, boss.box()):
            boss.hit(g)
            self.alive = False
            g.puff(self.x + 8, self.y + 8, gfx.GOLD)

    def draw(self, fb, cx, cy, g):
        # the star sprite points left natively
        fb.blit(g.common[18 + (1 if self.face > 0 else 0)], self.x - cx, self.y - cy, KEY)


# ---------------------------------------------------------------------------
class Enemy(Body):
    inhalable = True
    starkill = True
    frame = F_GUY
    gravity = True

    def __init__(self, px, py):
        self.x = px << 4
        self.y = py << 4
        self.vx = 0
        self.vy = 0
        self.face = -1
        self.alive = True
        self.sucked = False
        self.ground = False
        self.wall = 0
        self.t = 0
        self.state = 0
        self.st = 0

    def update(self, g):
        if self.sucked:
            p = g.player
            tx = p.cx() + 4 * p.face
            ty = p.cy()
            dx = tx - self.cx()
            dy = ty - self.cy()
            self.x += max(-56, min(56, dx << 4))
            self.y += max(-32, min(32, dy << 4))
            if overlap(self.box(), p.box()):
                self.alive = False
                p.full = True
                p.inhaling = False
                g.audio.sfx("catch")
            return
        self.t += 1
        self.ai(g)
        if self.gravity:
            self.vy += G
            if self.vy > MAXFALL:
                self.vy = MAXFALL
            move(self, g.level)
            if (self.y >> 4) > g.level.ph + 16:
                self.alive = False
        else:
            self.x += self.vx
            self.y += self.vy

    def ai(self, g):
        pass

    def kill(self, g):
        self.alive = False
        g.puff(self.cx(), self.cy(), gfx.WHITE)
        g.audio.sfx("defeat")
        g.score_kill()

    def draw(self, fb, cx, cy, g):
        f = self.frame + (((g.t >> 3) & 1) << 1)
        if self.face > 0:
            f += 1
        fb.blit(g.esheet[f], (self.x >> 4) - cx, (self.y >> 4) - cy, KEY)


class Flame(Enemy):
    """Original: waits 1s, jumps, lands, repeats."""
    frame = F_FLAME
    ox = 4
    oy = 6
    hw = 8
    hh = 10

    def ai(self, g):
        if self.state == 0:
            self.vx = 0
            self.st += 1
            if self.st >= 30:
                self.state = 1
                self.vy = -116
                self.st = 0
        elif self.ground and self.vy >= 0:
            self.state = 0
        self.face = 1 if g.player.cx() > self.cx() else -1


class Hopper(Flame):
    """New: a flame that hops towards the player."""

    def ai(self, g):
        if self.state == 0:
            self.vx = 0
            self.st += 1
            if self.st >= 40:
                self.state = 1
                self.vy = -100
                self.face = 1 if g.player.cx() > self.cx() else -1
                self.vx = 18 * self.face
                self.st = 0
        elif self.ground and self.vy >= 0:
            self.state = 0
            self.vx = 0


class Guy(Enemy):
    """Original: idle 1s, walk left 2s, walk right 2s, ..."""
    frame = F_GUY
    ox = 2
    oy = 4
    hw = 12
    hh = 12
    speed = 13

    def ai(self, g):
        self.st += 1
        if self.state == 0:
            self.vx = 0
            if self.st >= 30:
                self.state = 1
                self.st = 0
        else:
            if self.st >= 60 or self.wall:
                self.st = 0
                self.state = 2 if self.state == 1 else 1
            self.vx = -self.speed if self.state == 1 else self.speed
            self.face = -1 if self.state == 1 else 1


class Walker(Guy):
    """New: patrols, turning at walls and ledges."""
    speed = 16

    def ai(self, g):
        if self.face == 0:
            self.face = -1
        if self.ground:
            ahead = self.cx() + 8 * self.face
            foot = (self.y >> 4) + self.oy + self.hh + 2
            lvl = g.level
            v = lvl.cell(ahead >> 4, foot >> 4)
            if self.wall or not (lvl.S[v] or v == 3):
                self.face = -self.face
        self.vx = self.speed * self.face


class Bird(Enemy):
    """Original: flies left at a random speed, removed when off-screen."""
    frame = F_BIRD
    gravity = False
    ox = 3
    oy = 4
    hw = 10
    hh = 9

    def __init__(self, px, py, speed, face=-1):
        Enemy.__init__(self, px, py)
        self.face = face
        self.vx = speed * face
        self.base = py
        self.bob = (px * 7) & 31

    def ai(self, g):
        self.bob = (self.bob + 1) & 63
        b = self.bob
        off = b if b < 32 else 63 - b
        self.y = (self.base + (off >> 3) - 2) << 4
        x = self.x >> 4
        if x < g.cam_x - 48 or x > g.cam_x + 200 or x < -32 or x > g.level.pw + 32:
            self.alive = False

    def draw(self, fb, cx, cy, g):
        f = self.frame + (((g.t >> 3) & 1) << 1)
        if self.face > 0:
            f += 1
        fb.blit(g.esheet[f], (self.x >> 4) - cx, (self.y >> 4) - cy, KEY)


class Ember(Enemy):
    """Boss 2 projectile: arcs, lands and smoulders.  Can be inhaled."""
    ox = 1
    oy = 1
    hw = 6
    hh = 6

    def __init__(self, px, py, vx, vy):
        Enemy.__init__(self, px, py)
        self.vx = vx
        self.vy = vy
        self.life = 150

    def ai(self, g):
        if self.ground:
            self.vx = 0
        self.life -= 1
        if self.life <= 0:
            self.alive = False

    def draw(self, fb, cx, cy, g):
        if self.life < 30 and (self.life & 2):
            return
        fb.blit(g.small[gfx.S_SPARK + ((g.t >> 2) & 1)], (self.x >> 4) - cx, (self.y >> 4) - cy, KEY)


class Drop(Enemy):
    """Boss 4 rain: falls, cannot be inhaled."""
    inhalable = False
    starkill = False
    gravity = False
    ox = 2
    oy = 2
    hw = 4
    hh = 5

    def __init__(self, px, py, vy=40):
        Enemy.__init__(self, px, py)
        self.vy = vy

    def ai(self, g):
        if g.level.solid_at(self.cx(), (self.y >> 4) + 7):
            self.alive = False
            g.puff(self.cx(), (self.y >> 4) + 6, gfx.SKY, 2)

    def draw(self, fb, cx, cy, g):
        fb.blit(g.small[gfx.S_DROP], (self.x >> 4) - cx, (self.y >> 4) - cy, KEY)


class Bolt:
    """Boss 4 lightning column: telegraph, then strike."""
    inhalable = False
    starkill = False
    sucked = False

    def __init__(self, x, top, bottom, delay):
        self.x = x
        self.top = top
        self.bottom = bottom
        self.t = 0
        self.delay = delay
        self.alive = True

    def box(self):
        if self.delay <= self.t < self.delay + 10:
            return (self.x - 4, self.top, self.x + 3, self.bottom)
        return (-999, -999, -998, -998)

    def update(self, g):
        self.t += 1
        if self.t == self.delay:
            g.audio.sfx("thunder")
            g.shake = 8
            g.rumble(4)
        if self.t >= self.delay + 10:
            self.alive = False

    def kill(self, g):
        pass

    def draw(self, fb, cx, cy, g):
        x = self.x - cx
        if self.t < self.delay:
            if (self.t >> 1) & 1:
                for y in range(self.top - cy, self.bottom - cy, 6):
                    fb.vline(x, y, 3, gfx.GOLD)
        else:
            fb.fill_rect(x - 4, self.top - cy, 8, self.bottom - self.top, gfx.GOLD)
            fb.fill_rect(x - 2, self.top - cy, 4, self.bottom - self.top, gfx.WHITE)


# ---------------------------------------------------------------------------
class BirdSpawner:
    """Original: spawns a bird every 10 s at this point.  Here birds only
    spawn while the spawner is near the camera, so the device isn't busy
    simulating birds nobody can see."""

    def __init__(self, px, py):
        self.x = px
        self.y = py
        self.t = 20
        self.alive = True

    def update(self, g):
        if g.cam_x - 32 <= self.x <= g.cam_x + 128 + 96:
            self.t -= 1
            if self.t <= 0:
                self.t = 110 + ((self.x * 13 + g.t) % 40)
                n = 0
                for e in g.enemies:
                    if isinstance(e, Bird):
                        n += 1
                if n < 4:
                    speed = (12, 18, 26)[(g.t + self.y) % 3]
                    x = min(self.x, g.cam_x + 136)
                    g.enemies.append(Bird(x, self.y, speed))


class Item:
    def __init__(self, kind, px, py, arg=0):
        self.kind = kind
        self.x = px + 4
        self.y = py + 4
        self.arg = arg
        self.alive = True

    def box(self):
        return (self.x, self.y, self.x + 7, self.y + 7)

    def update(self, g):
        if overlap(self.box(), g.player.box()):
            self.alive = False
            g.collect(self)

    def draw(self, fb, cx, cy, g):
        bob = 1 if (g.t >> 4) & 1 else 0
        if self.kind == E_SHARD:
            if g.had_shard(self.arg):
                f = gfx.S_SHARD_E      # already collected on an earlier run
            else:
                f = gfx.S_SHARD2 if (g.t >> 3) & 1 else gfx.S_SHARD
        elif self.kind == E_BERRY:
            f = gfx.S_BERRY
        else:
            f = gfx.S_ONEUP
        fb.blit(g.small[f], self.x - cx, self.y - cy - bob, KEY)


class Door:
    def __init__(self, px, py, drawn=False):
        self.x = px
        self.y = py
        self.drawn = drawn    # doors spawned after a boss are drawn as sprites
        self.alive = True

    def box(self):
        return (self.x + 4, self.y + 2, self.x + 11, self.y + 15)

    def draw(self, fb, cx, cy, g):
        if not self.drawn:
            return
        x = self.x - cx
        y = self.y - cy
        D = g.wpal[4]
        fb.fill_rect(x + 1, y - 6, 14, 22, D)
        fb.fill_rect(x + 3, y - 4, 10, 20, g.wpal[2])
        fb.fill_rect(x + 5, y - 2, 6, 18, D)
        fb.blit(g.small[gfx.S_SHARD + ((g.t >> 3) & 1)], x + 4, y - 16, KEY)


class Sign:
    def __init__(self, px, py, idx):
        self.x = px
        self.y = py
        self.idx = idx

    def box(self):
        return (self.x - 4, self.y - 8, self.x + 19, self.y + 15)


class Platform:
    """Moving plank (3 tiles wide), one-way from above."""
    w = 48

    def __init__(self, px, py, vertical, rng):
        self.x0 = px
        self.y0 = py
        self.x = px
        self.y = py
        self.v = vertical
        self.rng = rng * 16
        self.d = 1
        self.dx = 0
        self.dy = 0
        self.t = 0

    def update(self, g):
        self.t += 1
        self.dx = 0
        self.dy = 0
        if self.t & 1:   # 15 px/s
            return
        if self.v:
            ny = self.y - self.d
            if ny < self.y0 - self.rng or ny > self.y0:
                self.d = -self.d
                ny = self.y - self.d
            self.dy = ny - self.y
            self.y = ny
        else:
            nx = self.x + self.d
            if nx > self.x0 + self.rng or nx < self.x0:
                self.d = -self.d
                nx = self.x + self.d
            self.dx = nx - self.x
            self.x = nx

    def draw(self, fb, cx, cy, g):
        s = g.esheet
        x = self.x - cx
        y = self.y - cy
        if x < -64 or x > 144 or y < -16 or y > 128:
            return
        fb.blit(s[F_PLANK], x - 16, y, KEY)
        fb.blit(s[F_PLANK + 2], x, y, KEY)
        fb.blit(s[F_PLANK + 4], x + 16, y, KEY)
        fb.blit(s[F_PLANK + 6], x + 32, y, KEY)
        fb.blit(s[F_PLANK + 8], x + 48, y, KEY)


# ---------------------------------------------------------------------------
# World 5 / 6 additions
class Puffer(Enemy):
    """Bubble Reef: swims after you and puffs up into a spiky ball now and then.
    Puffed up it can't be inhaled."""
    frame = F_FLAME
    gravity = False
    ox = 2
    oy = 4
    hw = 12
    hh = 9

    def ai(self, g):
        p = g.player
        self.st += 1
        big = self.st % 150 > 100
        self.inhalable = not big
        self.oy = 1 if big else 4
        self.hh = 14 if big else 9
        if big:
            self.vx = 0
            self.vy = 0
            return
        dx = p.cx() - self.cx()
        dy = p.cy() - self.cy()
        if abs(dx) < 96 and abs(dy) < 64:
            self.face = 1 if dx > 0 else -1
            self.vx = 6 * self.face
            self.vy = 4 if dy > 4 else -4 if dy < -4 else 0
        else:
            self.vx = 0
            self.vy = 2 if (self.st >> 5) & 1 else -2
        if g.level.solid_at(self.cx() + 8 * self.face, self.cy()):
            self.vx = 0
        if g.level.solid_at(self.cx(), self.cy() + (8 if self.vy > 0 else -6)):
            self.vy = 0

    def draw(self, fb, cx, cy, g):
        if not self.inhalable:
            f = X_PUFFBIG + (1 if self.face > 0 else 0)
            if self.st % 150 < 106 and (self.st & 2):
                f = self.frame + (1 if self.face > 0 else 0)
        else:
            f = self.frame + (((g.t >> 3) & 1) << 1) + (1 if self.face > 0 else 0)
        fb.blit(g.esheet[f], (self.x >> 4) - cx, (self.y >> 4) - cy, KEY)


class Jelly(Enemy):
    """Bubble Reef: drifts and pulses.  Too stingy to inhale - shoot it."""
    inhalable = False
    gravity = False
    ox = 2
    oy = 1
    hw = 12
    hh = 12

    def __init__(self, px, py):
        Enemy.__init__(self, px, py)
        self.base = py

    def ai(self, g):
        self.st += 1
        ph = self.st % 64
        off = ph if ph < 32 else 63 - ph
        self.y = (self.base - 12 + (off * 3 >> 2)) << 4
        p = g.player
        dx = p.cx() - self.cx()
        if abs(dx) < 80 and (self.st & 3) == 0:
            nx = self.x + (8 if dx > 0 else -8)
            if not g.level.solid_at((nx >> 4) + 8, self.cy()):
                self.x = nx
        self.vx = 0
        self.vy = 0

    def draw(self, fb, cx, cy, g):
        f = X_JELLY + (2 if (self.st % 64) < 32 else 0)
        fb.blit(g.esheet[f], (self.x >> 4) - cx, (self.y >> 4) - cy, KEY)


class Saw(Walker):
    """Clockwork Keep: a rolling sawblade.  Can't be inhaled; stars bounce off."""
    inhalable = False
    starkill = False
    speed = 22
    ox = 2
    oy = 2
    hw = 12
    hh = 14

    def draw(self, fb, cx, cy, g):
        fb.blit(g.esheet[X_SAW + ((g.t >> 1) & 1) * 2], (self.x >> 4) - cx, (self.y >> 4) - cy, KEY)


class Spring:
    """Clockwork Keep: bounce pad.  Land on it to be launched high."""

    def __init__(self, px, py):
        self.x = px
        self.y = py
        self.t = 0

    def update(self, g):
        if self.t:
            self.t -= 1
        p = g.player
        if p.dead or p.vy < 0:
            return
        l, t, r, b = p.box()
        if r >= self.x + 2 and l <= self.x + 13 and self.y + 6 <= b <= self.y + 14:
            p.y = (self.y + 7 - p.oy - p.hh) << 4
            p.vy = -SPRING
            p.jumps = 1
            p.ground = False
            self.t = 8
            g.audio.sfx("boing")

    def draw(self, fb, cx, cy, g):
        fb.blit(g.esheet[X_SPRING + (2 if self.t else 0)], self.x - cx, self.y - cy, KEY)
