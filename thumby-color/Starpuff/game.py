# Game flow: title, menus, world map, gameplay, results, ending.
import gc

from hal import UP, DOWN, LEFT, RIGHT, A, B, LB, RB, MENU
import gfx
from gfx import (load_sheet, text_c, text_sh, text_csh, text_col, panel, wrap,
                 BLACK, WHITE, DARK, GOLD, PINK, LPINK, RED, MAROON, GREY, DGREY)
from audio import Audio
from save import Save, NWORLDS, nstages, is_boss, TOTAL_SHARDS, MAIN_WORLDS
from level import Level
from actors import (Player, Flame, Hopper, Guy, Walker, BirdSpawner, Item, Door, Sign,
                    Platform, overlap, MAX_HP,
                    E_PLAYER, E_FLAME, E_GUY, E_BIRDS, E_DOOR, E_SIGN, E_SHARD, E_BERRY,
                    E_ONEUP, E_MOVH, E_MOVV, E_HOPPER, E_WALKER, E_BOSS,
                    E_PUFFER, E_JELLY, E_SAW, E_SPRING, Puffer, Jelly, Saw, Spring,
                    X_TOGA_ON, X_TOGA_OFF, X_TOGB_ON, X_TOGB_OFF, X_CRUMBLE,
                    X_SWITCH_A, X_SWITCH_B)
from level import C_TOG_A, C_TOG_B, C_CRUMBLE, C_SWITCH, CRUMBLE_SHAKE
from wdata import WORLDS, KEY

START_LIVES = 3
MAX_LIVES = 9

OPT_MUSIC = 0
OPT_SFX = 1
OPT_RUMBLE = 2


def stage_label(w, s):
    return "%d-%s" % (w + 1, "B" if is_boss(w, s) else str(s + 1))


class Game:
    def __init__(self, hal):
        self.hal = hal
        self.save = Save(hal)
        self.audio = Audio(hal)
        self.apply_settings()
        self.common = load_sheet("assets/common.bin")
        self.small = load_sheet("assets/small.bin")
        self.clouds = load_sheet("assets/cloud.bin")
        self.scene = None
        self.pending = None
        self.t = 0
        self.lives = START_LIVES
        self.rumble_t = 0
        self._rumbling = False
        self.quit = False
        self.logo = None

    def apply_settings(self):
        self.audio.music_on = self.save.opt(OPT_MUSIC)
        self.audio.sfx_on = self.save.opt(OPT_SFX)

    def rumble(self, n):
        if self.save.opt(OPT_RUMBLE):
            self.rumble_t = max(self.rumble_t, n)

    def go(self, cls, *args):
        """Switch scene after the current update (old scene is freed first)."""
        self.pending = (cls, args)

    def _switch(self):
        cls, args = self.pending
        self.pending = None
        self.scene = None
        gc.collect()
        self.scene = cls(self, *args)
        gc.collect()

    def run(self, first=None, args=()):
        self.pending = (first or Title, args)
        self._switch()
        prev = 0
        hal = self.hal
        while not self.quit:
            fb, b = hal.frame()
            pressed = b & ~prev
            prev = b
            self.t += 1
            self.scene.update(b, pressed)
            if self.quit:
                break
            if self.pending:
                self._switch()
            self.scene.draw(fb)
            self.audio.update()
            if self.rumble_t > 0:
                self.rumble_t -= 1
                if not self._rumbling:
                    hal.rumble(0.7)
                    self._rumbling = True
            elif self._rumbling:
                hal.rumble(0)
                self._rumbling = False
        hal.shutdown()


# ---------------------------------------------------------------------------
class Menu:
    def __init__(self, game, n, start=0):
        self.game = game
        self.n = n
        self.i = start

    def update(self, pressed):
        a = self.game.audio
        if pressed & UP:
            self.i = (self.i - 1) % self.n
            a.sfx("move")
        elif pressed & DOWN:
            self.i = (self.i + 1) % self.n
            a.sfx("move")
        elif pressed & A:
            a.sfx("ok")
            return self.i
        elif pressed & B:
            a.sfx("back")
            return -2
        return -1

    def draw(self, fb, labels, x, y, col, sel, gap=11, cursor=None):
        for i, s in enumerate(labels):
            c = sel if i == self.i else col
            text_sh(fb, s, x, y + i * gap, c)
        if cursor is not None:
            bob = 1 if (self.game.t >> 3) & 1 else 0
            fb.blit(cursor, x - 11 + bob, y + self.i * gap, KEY)


def draw_backdrop(fb, game, w, ground=100):
    """Sky, drifting clouds, pillars and ground in world w's colours."""
    pal = WORLDS[w][1]
    fb.fill(pal[0])
    t = game.t
    cl = game.clouds[w]
    fb.blit(cl, 140 - ((t >> 2) % 200), 8, KEY)
    fb.blit(cl, 160 - ((t >> 3) % 240), 40, KEY)
    for x, h in ((6, 38), (30, 24), (92, 44), (112, 28)):
        fb.fill_rect(x, ground - h, 14, h, pal[1])
        fb.rect(x, ground - h, 14, h + 1, pal[2])
    fb.fill_rect(0, ground, 128, 128 - ground, pal[2])
    fb.hline(0, ground, 128, pal[4])
    for x in range(0, 128, 4):
        fb.pixel(x + (2 if (x >> 2) & 1 else 0), ground + 2, pal[1])


# ---------------------------------------------------------------------------
class Title:
    def __init__(self, game):
        self.game = game
        self.mode = 0          # 0 press A, 1 menu, 2 confirm erase
        self.menu = None
        if game.logo is None:
            game.logo = (gfx.big_text("STAR", 3, PINK, MAROON)[0],
                         gfx.big_text("PUFF", 3, GOLD, MAROON)[0])
        game.audio.play(0)
        self.build_menu()

    def build_menu(self):
        g = self.game
        self.items = []
        if g.save.exists:
            self.items.append(("CONTINUE", self.cont))
        self.items.append(("NEW GAME", self.new))
        self.items.append(("OPTIONS", lambda: g.go(Options)))
        self.items.append(("CREDITS", lambda: g.go(Credits, False)))
        self.items.append(("QUIT", self.quit))
        self.menu = Menu(g, len(self.items))

    def cont(self):
        g = self.game
        g.lives = START_LIVES
        w, s = g.save.next_stage()
        g.go(WorldMap, w, s)

    def new(self):
        if self.game.save.exists:
            self.mode = 2
            return
        self.start_new()

    def start_new(self):
        g = self.game
        g.save.reset(keep_settings=True)
        g.save.write()
        g.lives = START_LIVES
        g.go(Play, 0, 0)

    def quit(self):
        self.game.quit = True

    def update(self, held, pressed):
        if self.mode == 0:
            if pressed & (A | MENU):
                self.game.audio.sfx("ok")
                self.mode = 1
        elif self.mode == 1:
            r = self.menu.update(pressed)
            if r >= 0:
                self.items[r][1]()
            elif r == -2:
                self.mode = 0
        else:
            if pressed & A:
                self.game.audio.sfx("ok")
                self.start_new()
            elif pressed & B:
                self.game.audio.sfx("back")
                self.mode = 1

    def draw(self, fb):
        g = self.game
        draw_backdrop(fb, g, 0, 108)
        t = g.t
        fb.blit(g.logo[0], 2, 4 + (1 if (t >> 4) & 1 else 0), KEY)
        fb.blit(g.logo[1], 24, 32 + (0 if (t >> 4) & 1 else 1), KEY)
        if g.save.completed():
            fb.blit(g.small[gfx.S_SHARD + ((t >> 3) & 1)], 116, 4, KEY)
        if g.save.true_completed():
            fb.blit(g.small[gfx.S_SHARD + ((t >> 3) & 1)], 116, 14, KEY)
        if self.mode == 0:
            bob = (t >> 3) & 3
            bob = bob if bob < 2 else 3 - bob
            fb.blit(g.common[0], 56, 90 - bob, KEY)
            if (t >> 4) & 1:
                text_csh(fb, "PRESS A", 74, WHITE, MAROON)
            text_c(fb, "PORT FOR THUMBY", 112, MAROON)
            text_c(fb, "COLOR", 120, MAROON)
        elif self.mode == 1:
            n = len(self.items)
            y = 120 - n * 11
            panel(fb, 24, y - 4, 92, n * 11 + 6, LPINK, MAROON)
            self.menu.draw(fb, [it[0] for it in self.items], 40, y, MAROON, RED,
                           cursor=g.small[gfx.S_CURSOR])
        else:
            panel(fb, 6, 70, 116, 50, LPINK, MAROON)
            text_c(fb, "ERASE SAVE AND", 76, MAROON)
            text_c(fb, "START OVER?", 86, MAROON)
            text_c(fb, "A:YES  B:NO", 104, RED)


# ---------------------------------------------------------------------------
class Options:
    def __init__(self, game):
        self.game = game
        self.menu = Menu(game, 5)
        self.confirm = False

    def labels(self):
        s = self.game.save
        onoff = lambda b: "ON" if s.opt(b) else "OFF"
        return ["MUSIC  " + onoff(OPT_MUSIC), "SOUND  " + onoff(OPT_SFX),
                "RUMBLE " + onoff(OPT_RUMBLE), "ERASE SAVE", "BACK"]

    def leave(self):
        g = self.game
        g.go(Title)

    def update(self, held, pressed):
        g = self.game
        if self.confirm:
            if pressed & A:
                g.save.reset(keep_settings=True)
                g.save.write()
                g.audio.sfx("ok")
                self.confirm = False
            elif pressed & B:
                self.confirm = False
            return
        r = self.menu.update(pressed)
        if r in (0, 1, 2):
            g.save.toggle(r)
            g.apply_settings()
            if r == 0 and g.audio.music_on:
                sid = g.audio.song_id
                g.audio.song_id = -2
                g.audio.play(sid if sid >= 0 else 0)
            if r == 2:
                g.rumble(6)
        elif r == 3:
            self.confirm = True
        elif r == 4 or r == -2:
            self.leave()

    def draw(self, fb):
        g = self.game
        draw_backdrop(fb, g, 0)
        panel(fb, 8, 8, 112, 112, LPINK, MAROON)
        text_c(fb, "OPTIONS", 16, RED)
        fb.hline(24, 26, 80, PINK)
        self.menu.draw(fb, self.labels(), 28, 36, MAROON, RED, gap=14,
                       cursor=g.small[gfx.S_CURSOR])
        if self.confirm:
            panel(fb, 10, 44, 108, 40, WHITE, MAROON)
            text_c(fb, "ERASE ALL", 50, MAROON)
            text_c(fb, "PROGRESS?", 60, MAROON)
            text_c(fb, "A:YES  B:NO", 72, RED)


# ---------------------------------------------------------------------------
CREDITS = (
    ("STARPUFF", GOLD), ("", 0),
    ("ORIGINAL GAME", PINK), ("AND ALL ART", PINK), ("JSLEGEND", WHITE),
    ("KIRBY-LIKE-TS", LPINK), ("MIT LICENSE", LPINK), ("", 0),
    ("THUMBY COLOR", PINK), ("PORT, NEW", PINK), ("LEVELS, BOSSES", PINK),
    ("AND MUSIC", PINK), ("MADE FOR THIS", WHITE), ("PORT", WHITE), ("", 0),
    ("RUNS ON", PINK), ("MICROPYTHON", WHITE), ("& THE THUMBY", WHITE), ("COLOR ENGINE", WHITE),
    ("", 0), ("THANKS FOR", GOLD), ("PLAYING!", GOLD),
)


class Credits:
    def __init__(self, game, ending, true_end=False):
        self.game = game
        self.ending = ending
        self.true_end = true_end
        self.y = 128
        if not ending:
            game.audio.play(6)

    def update(self, held, pressed):
        g = self.game
        self.y -= 1 if not (held & (A | DOWN)) else 3
        end = self.y + len(CREDITS) * 12
        if pressed & B or end < -10:
            if self.ending:
                g.go(TheEnd, self.true_end)
            else:
                g.go(Title)

    def draw(self, fb):
        fb.fill(DARK)
        g = self.game
        for i, (s, c) in enumerate(CREDITS):
            y = self.y + i * 12
            if -8 < y < 128 and s:
                text_c(fb, s, y, c)


class TheEnd:
    def __init__(self, game, true_end=False):
        self.game = game
        self.true_end = true_end
        self.t = 0

    def update(self, held, pressed):
        self.t += 1
        if self.t > 60 and pressed & (A | B):
            self.game.go(Title)

    def draw(self, fb):
        g = self.game
        draw_backdrop(fb, g, 5 if self.true_end else 0)
        text_col(fb, "TRUE END" if self.true_end else "THE END", 30, GOLD, MAROON)
        n = g.save.total_shards()
        fb.blit(g.small[gfx.S_SHARD + ((g.t >> 3) & 1)], 38, 54, KEY)
        text_sh(fb, "%d/%d" % (n, TOTAL_SHARDS), 50, 54, WHITE, MAROON)
        if n == TOTAL_SHARDS:
            text_csh(fb, "PERFECT!", 66, GOLD, MAROON)
        elif not self.true_end:
            text_csh(fb, "NEW WORLDS", 66, WHITE, MAROON)
            text_csh(fb, "ARE OPEN!", 76, WHITE, MAROON)
        fb.blit(g.common[0], 56, 84 - ((g.t >> 3) & 1), KEY)
        if self.t > 60:
            text_csh(fb, "A: TITLE", 112, WHITE, MAROON)


class Ending:
    PAGES = ("THE STORM|CLOUD IS GONE!", "BLUE SKIES ARE|BACK OVER ALL|FOUR LANDS.",
             "STARPUFF CAN|FINALLY TAKE|A NAP...",
             "...BUT A TICKING|SOUND RISES|FROM THE SEA!")
    TRUE_PAGES = ("GEARHEART HAS|WOUND DOWN.", "THE CLOCKWORK|KEEP FALLS|SILENT...",
                  "AND THE REEF|SPARKLES ONCE|MORE.", "STARPUFF HAS|SAVED EVERY|LAND!")

    def __init__(self, game, true_end=False):
        self.game = game
        self.true_end = true_end
        self.pages = self.TRUE_PAGES if true_end else self.PAGES
        self.page = 0
        self.t = 0
        game.audio.play(7)

    def update(self, held, pressed):
        self.t += 1
        if (self.t > 20 and pressed & A) or self.t > 180:
            self.page += 1
            self.t = 0
            if self.page >= len(self.pages):
                self.game.go(Credits, True, self.true_end)

    def draw(self, fb):
        g = self.game
        if self.true_end:
            draw_backdrop(fb, g, (5, 5, 4, 0)[self.page])
        else:
            draw_backdrop(fb, g, (1, 2, 0, 4)[self.page])
        lines = self.pages[self.page].split("|")
        panel(fb, 4, 10, 120, len(lines) * 10 + 10, LPINK, MAROON)
        for i, s in enumerate(lines):
            text_c(fb, s, 16 + i * 10, MAROON)
        y = 84 if self.page < 2 else 88
        f = 0 if self.page < 2 else 2
        fb.blit(g.common[f], 56 + (self.t >> 3) % 2, y, KEY)


class GameOver:
    def __init__(self, game, w, s):
        self.game = game
        self.w = w
        self.s = s
        self.menu = Menu(game, 2)
        self.t = 0
        game.audio.play(9)

    def update(self, held, pressed):
        self.t += 1
        if self.t < 30:
            return
        r = self.menu.update(pressed)
        g = self.game
        if r == 0:
            g.lives = START_LIVES
            g.go(WorldMap, self.w, self.s)
        elif r == 1:
            g.go(Title)

    def draw(self, fb):
        g = self.game
        fb.fill(DARK)
        text_col(fb, "GAME OVER", 30, RED, MAROON)
        fb.blit(g.common[1], 56, 50, KEY)
        if self.t >= 30:
            self.menu.draw(fb, ["CONTINUE", "TITLE"], 44, 84, GREY, WHITE,
                           cursor=g.small[gfx.S_CURSOR])


# ---------------------------------------------------------------------------
NODE_XS = {4: (18, 46, 74, 106), 5: (14, 38, 62, 86, 112)}
NODE_Y = 70


class WorldMap:
    def __init__(self, game, w, s):
        self.game = game
        self.w = w
        self.s = s
        game.audio.play(6)

    def pick_stage(self, w):
        sv = self.game.save
        for s in range(nstages(w)):
            if sv.unlocked(w, s) and not sv.cleared(w, s):
                return s
        return 0

    def update(self, held, pressed):
        g = self.game
        sv = g.save
        a = g.audio
        if pressed & RIGHT and self.s < nstages(self.w) - 1 and sv.unlocked(self.w, self.s + 1):
            self.s += 1
            a.sfx("move")
        elif pressed & LEFT and self.s > 0:
            self.s -= 1
            a.sfx("move")
        elif pressed & (DOWN | RB) and self.w < NWORLDS - 1 and sv.world_unlocked(self.w + 1):
            self.w += 1
            self.s = self.pick_stage(self.w)
            a.sfx("ok")
        elif pressed & (UP | LB) and self.w > 0:
            self.w -= 1
            self.s = self.pick_stage(self.w)
            a.sfx("ok")
        elif pressed & A and sv.unlocked(self.w, self.s):
            a.sfx("ok")
            g.go(Play, self.w, self.s)
        elif pressed & (B | MENU):
            a.sfx("back")
            g.go(Title)

    def draw(self, fb):
        g = self.game
        sv = g.save
        w = self.w
        name, pal, stages = WORLDS[w]
        draw_backdrop(fb, g, w, 92)
        ui, ui2 = pal[5], pal[6]
        # header
        panel(fb, 0, 0, 128, 24, pal[1], pal[4], pal[0])
        text_c(fb, "WORLD %d" % (w + 1), 3, ui)
        text_c(fb, name, 13, ui)
        if w > 0:
            fb.text("<", 2, 8, ui)
        if w < NWORLDS - 1 and sv.world_unlocked(w + 1):
            fb.text(">", 119, 8, ui)
        NODE_X = NODE_XS[nstages(w)]
        # path
        for x in range(NODE_X[0], NODE_X[-1], 4):
            fb.fill_rect(x, NODE_Y + 5, 2, 2, pal[4])
        for s in range(nstages(w)):
            x = NODE_X[s]
            y = NODE_Y
            unlocked = sv.unlocked(w, s)
            boss = is_boss(w, s)
            if boss:
                fb.fill_rect(x - 8, y - 6, 16, 16, pal[4])
                fb.fill_rect(x - 7, y - 5, 14, 14, GOLD if sv.cleared(w, s) else pal[2])
                fb.blit(g.small[gfx.S_BOSS if unlocked else gfx.S_LOCK], x - 4, y - 2, KEY)
            else:
                fb.fill_rect(x - 6, y - 4, 12, 12, pal[4])
                fb.fill_rect(x - 5, y - 3, 10, 10, GOLD if sv.cleared(w, s) else pal[1])
                if unlocked:
                    fb.text(str(s + 1), x - 3, y - 1, pal[4])
                else:
                    fb.blit(g.small[gfx.S_LOCK], x - 4, y - 2, KEY)
                m = sv.shards(w, s)
                for k in range(3):
                    fb.fill_rect(x - 5 + k * 4, y + 11, 2, 2, GOLD if m & (1 << k) else pal[4])
        # hero cursor
        bob = 1 if (g.t >> 3) & 1 else 0
        fb.blit(g.common[0], NODE_X[self.s] - 8, NODE_Y - 22 - bob, KEY)
        # footer
        panel(fb, 0, 100, 128, 28, pal[1], pal[4], pal[0])
        text_c(fb, stages[self.s], 104, ui)
        fb.text(stage_label(w, self.s), 3, 116, ui)
        n = sv.total_shards()
        fb.blit(g.small[gfx.S_SHARD], 36, 116, KEY)
        fb.text("%d/%d" % (n, TOTAL_SHARDS), 46, 116, ui)
        fb.blit(g.small[gfx.S_ONEUP], 92, 116, KEY)
        fb.text("x%d" % g.lives, 102, 116, ui)


# ---------------------------------------------------------------------------
class Play:
    """One stage.  Also acts as the world object passed to actors."""

    def __init__(self, game, w, s):
        self.game = game
        self.w = w
        self.s = s
        self.audio = game.audio
        self.common = game.common
        self.small = game.small
        self.esheet = None
        self.bsheet = None
        self.level = None
        gc.collect()
        self.level = Level("assets/l%d%d.bin" % (w, s))
        self.esheet = load_sheet("assets/e%d.bin" % w)
        if self.level.is_boss:
            self.bsheet = load_sheet("assets/b%d.bin" % self.level.boss)
        self.wpal = WORLDS[w][1]
        self.t = 0
        self.saved_mask = game.save.shards(w, s)
        self.reset()
        self.state = 0     # 0 intro, 1 play, 2 pause, 3 dead, 4 clear
        self.st = 0
        self.pause_menu = Menu(game, 3)
        self.audio.stop()

    def reset(self):
        lvl = self.level
        self.enemies = []
        self.items = []
        self.stars = []
        self.parts = []
        self.platforms = []
        self.doors = []
        self.signs = []
        self.spawners = []
        self.springs = []
        self.toggle_cd = 0
        self.boss = None
        self.boss_ref = None
        self.player = None
        self.shards = 0
        self.kills = 0
        self.shake = 0
        self.sign = None
        from bosses import BOSSES
        for t, x, y, a in lvl.ents:
            if t == E_PLAYER:
                self.player = Player(x, y)
            elif t == E_FLAME:
                self.enemies.append(Flame(x, y))
            elif t == E_HOPPER:
                self.enemies.append(Hopper(x, y))
            elif t == E_GUY:
                self.enemies.append(Guy(x, y))
            elif t == E_WALKER:
                self.enemies.append(Walker(x, y))
            elif t == E_BIRDS:
                self.spawners.append(BirdSpawner(x, y))
            elif t == E_DOOR:
                self.doors.append(Door(x, y))
            elif t == E_SIGN:
                self.signs.append(Sign(x, y, a))
            elif t in (E_SHARD, E_BERRY, E_ONEUP):
                self.items.append(Item(t, x, y, a))
            elif t in (E_MOVH, E_MOVV):
                self.platforms.append(Platform(x, y, t == E_MOVV, a))
            elif t == E_BOSS:
                self.boss = BOSSES[a](self, x, y)
                self.boss_ref = self.boss
            elif t == E_PUFFER:
                self.enemies.append(Puffer(x, y))
            elif t == E_JELLY:
                self.enemies.append(Jelly(x, y))
            elif t == E_SAW:
                self.enemies.append(Saw(x, y))
            elif t == E_SPRING:
                self.springs.append(Spring(x, y))
        p = self.player
        self.cam_x = 0
        self.cam_y = 0
        self.update_camera(True)

    # -------------------------------------------------- hooks used by actors
    def rumble(self, n):
        self.game.rumble(n)

    def puff(self, x, y, color, n=5):
        if len(self.parts) > 40:
            return
        for i in range(n):
            k = (self.t + i * 5) & 7
            vx = (-3, -2, -1, 1, 2, 3, -2, 2)[k]
            vy = (-3, -2, -4, -3, -2, -4, -1, -1)[(k + i) & 7]
            self.parts.append([x, y, vx, vy, 10 + (i & 3), color])

    def score_kill(self):
        self.kills += 1

    def had_shard(self, i):
        return bool(self.saved_mask & (1 << i))

    def collect(self, item):
        a = self.audio
        if item.kind == E_SHARD:
            self.shards |= 1 << item.arg
            a.sfx("shard")
            self.puff(item.x + 4, item.y + 4, gfx.GOLD, 6)
        elif item.kind == E_BERRY:
            self.player.hp = min(MAX_HP, self.player.hp + 2)
            a.sfx("heal")
        else:
            self.game.lives = min(MAX_LIVES, self.game.lives + 1)
            a.sfx("oneup")

    def toggle(self):
        """Flip the red/blue switch blocks (switch bump, star, or boss stomp)."""
        if self.toggle_cd:
            return
        self.toggle_cd = 12
        lvl = self.level
        lvl.toggle()
        self.audio.sfx("toggle")
        # never leave the player stuck inside a block that just appeared
        p = self.player
        for _ in range(3):
            l, t, r, b = p.box()
            if not lvl.box_solid(l, t, r, b):
                break
            p.y -= 16 << 4
            p.vy = 0

    def on_player_dead(self):
        self.state = 3
        self.st = 0
        self.audio.stop()

    def on_boss_defeated(self, boss):
        self.boss = None
        self.doors.append(Door(56, 96, True))
        self.audio.play(8)
        self.puff(64, 60, gfx.GOLD, 8)

    # ---------------------------------------------------------- update
    def update_camera(self, snap=False):
        p = self.player
        lvl = self.level
        tx = p.cx() - 64 + p.face * 12
        ty = p.cy() - 72
        tx = max(0, min(lvl.pw - 128, tx))
        ty = max(0, min(lvl.ph - 128, ty))
        if snap:
            self.cam_x = tx
            self.cam_y = ty
            return
        dx = tx - self.cam_x
        dy = ty - self.cam_y
        self.cam_x += (dx + 3) >> 2 if dx > 0 else -((-dx + 3) >> 2)
        self.cam_y += (dy + 3) >> 2 if dy > 0 else -((-dy + 3) >> 2)

    def finish(self):
        g = self.game
        w, s = self.w, self.s
        if is_boss(w, s) and w == MAIN_WORLDS - 1:
            g.go(Ending)
        elif is_boss(w, s) and w == NWORLDS - 1:
            g.go(Ending, True)
        elif is_boss(w, s):
            g.go(WorldMap, w + 1, 0)
        else:
            g.go(WorldMap, w, s + 1)

    def update(self, held, pressed):
        self.t += 1
        st = self.state
        if st == 0:
            self.st += 1
            if self.st > 50 or (self.st > 12 and pressed & (A | B)):
                self.state = 1
                self.audio.play(self.level.music)
            return
        if st == 2:
            r = self.pause_menu.update(pressed)
            if r == 0 or r == -2 or pressed & MENU:
                self.state = 1
                self.audio.play(self.level.music)
            elif r == 1:
                self.game.go(Play, self.w, self.s)
            elif r == 2:
                self.game.go(WorldMap, self.w, self.s)
            return
        if st == 4:
            self.st += 1
            if (self.st > 40 and pressed & A) or self.st > 210:
                self.finish()
            return
        if st == 1 and pressed & MENU:
            self.state = 2
            self.pause_menu.i = 0
            self.audio.sfx("pause")
            self.audio.stop()
            return
        p = self.player
        if st == 3:
            self.st += 1
            p.update(self, 0, 0)
            if self.st > 75:
                g = self.game
                g.lives -= 1
                if g.lives <= 0:
                    g.go(GameOver, self.w, self.s)
                else:
                    g.go(Play, self.w, self.s)
            return
        for pl in self.platforms:
            pl.update(self)
        if self.toggle_cd:
            self.toggle_cd -= 1
        p.update(self, held, pressed)
        for sp in self.springs:
            sp.update(self)
        if self.level.crumbling:
            self.level.update_crumbles(p.box())
        if self.state != 1:
            return
        self.update_camera()
        # inhale
        if p.inhaling:
            z = p.zone()
            for e in self.enemies:
                if e.inhalable and not e.sucked and e.alive and overlap(z, e.box()):
                    e.sucked = True
        else:
            for e in self.enemies:
                e.sucked = False
        ax0 = self.cam_x - 48
        ax1 = self.cam_x + 176
        pb = p.box()
        for e in self.enemies:
            if e.sucked or ax0 <= (e.x >> 4) <= ax1 or self.boss_ref is not None:
                e.update(self)
                if e.alive and not e.sucked and not p.dead and not p.inv and overlap(e.box(), pb):
                    b = e.box()
                    p.hurt(self, (b[0] + b[2]) >> 1)
        self.enemies = [e for e in self.enemies if e.alive]
        for sp in self.spawners:
            sp.update(self)
        for s in self.stars:
            s.update(self)
        self.stars = [s for s in self.stars if s.alive]
        for it in self.items:
            if ax0 <= it.x <= ax1:
                it.update(self)
        self.items = [i for i in self.items if i.alive]
        if self.boss is not None:
            self.boss.update(self)
        if not p.dead:
            pb = p.box()
            for d in self.doors:
                if overlap(pb, d.box()):
                    self.clear()
                    break
            self.sign = None
            for sg in self.signs:
                if overlap(pb, sg.box()):
                    self.sign = self.level.texts[sg.idx] if sg.idx < len(self.level.texts) else None
        for q in self.parts:
            q[0] += q[2]
            q[1] += q[3]
            q[3] += 1 if self.t & 1 else 0
            q[4] -= 1
        self.parts = [q for q in self.parts if q[4] > 0]
        if self.shake:
            self.shake -= 1

    def clear(self):
        self.state = 4
        self.st = 0
        self.audio.play(8)
        self.audio.sfx("door")
        self.player.frozen = True
        self.game.save.record(self.w, self.s, self.shards)

    # ---------------------------------------------------------- draw
    def draw(self, fb):
        if self.state == 0:
            self.draw_intro(fb)
            return
        sx = 0
        if self.shake:
            sx = 2 if self.shake & 2 else -2
        cx = self.cam_x + sx
        cy = self.cam_y
        self.level.draw(fb, cx, cy)
        if self.level.dyn:
            self.draw_dyn(fb, cx, cy)
        for sp in self.springs:
            sp.draw(fb, cx, cy, self)
        for pl in self.platforms:
            pl.draw(fb, cx, cy, self)
        for d in self.doors:
            d.draw(fb, cx, cy, self)
        for it in self.items:
            if -16 < it.x - cx < 136:
                it.draw(fb, cx, cy, self)
        for e in self.enemies:
            if -24 < (e.x >> 4) - cx < 136:
                e.draw(fb, cx, cy, self)
        if self.boss is not None:
            self.boss.draw(fb, cx, cy, self)
        for s in self.stars:
            s.draw(fb, cx, cy, self)
        self.player.draw(fb, cx, cy, self)
        for q in self.parts:
            fb.fill_rect(q[0] - cx, q[1] - cy, 2, 2, q[5])
        self.draw_hud(fb)
        if self.sign and self.state == 1:
            lines = wrap(self.sign)
            h = len(lines) * 9 + 6
            panel(fb, 2, 126 - h, 124, h, LPINK, MAROON)
            for i, s in enumerate(lines):
                text_c(fb, s, 130 - h + i * 9, MAROON)
        if self.state == 2:
            panel(fb, 20, 34, 88, 60, LPINK, MAROON)
            text_c(fb, "PAUSED", 40, RED)
            self.pause_menu.draw(fb, ["RESUME", "RETRY", "MAP"], 46, 56, MAROON, RED,
                                 cursor=self.small[gfx.S_CURSOR])
        elif self.state == 4:
            self.draw_clear(fb)

    def draw_dyn(self, fb, cx, cy):
        lvl = self.level
        es = self.esheet
        st = lvl.toggle_state
        cr = lvl.crumbling
        for x, y, c, i in lvl.dyn:
            sx = x - cx
            sy = y - cy
            if sx < -16 or sx > 128 or sy < -16 or sy > 128:
                continue
            if c == C_TOG_A:
                f = X_TOGA_ON if st == 0 else X_TOGA_OFF
            elif c == C_TOG_B:
                f = X_TOGB_ON if st == 1 else X_TOGB_OFF
            elif c == C_SWITCH:
                f = X_SWITCH_A if st == 0 else X_SWITCH_B
            else:
                t = cr.get(i, -1)
                if t >= CRUMBLE_SHAKE:
                    continue
                f = X_CRUMBLE
                if t >= 0:
                    f += 2
                    sx += 1 if t & 2 else -1
            fb.blit(es[f], sx, sy, KEY)

    def draw_hud(self, fb):
        sm = self.small
        p = self.player
        for i in range(MAX_HP):
            fb.blit(sm[gfx.S_HEART if i < p.hp else gfx.S_HEART_E], 2 + i * 9, 2, KEY)
        fb.blit(sm[gfx.S_ONEUP], 98, 2, KEY)
        text_sh(fb, "x%d" % self.game.lives, 108, 2, WHITE)
        if self.boss_ref is None:
            m = self.shards | self.saved_mask
            for k in range(3):
                fb.blit(sm[gfx.S_SHARD if m & (1 << k) else gfx.S_SHARD_E], 50 + k * 10, 2, KEY)
        else:
            b = self.boss_ref
            fb.blit(sm[gfx.S_BOSS], 6, 119, KEY)
            fb.fill_rect(17, 120, 104, 6, DARK)
            w = 102 * max(0, b.hp) // b.max_hp
            fb.fill_rect(18, 121, w, 4, RED)
            fb.hline(18, 121, w, PINK)

    def draw_intro(self, fb):
        w, s = self.w, self.s
        name, pal, stages = WORLDS[w]
        fb.fill(pal[4])
        fb.fill_rect(0, 40, 128, 48, pal[1])
        fb.hline(0, 40, 128, pal[2])
        fb.hline(0, 87, 128, pal[2])
        if self.level.is_boss:
            text_c(fb, "BOSS!", 48, RED if (self.t >> 2) & 1 else pal[5])
            text_c(fb, stages[s], 66, pal[5])
        else:
            text_c(fb, "STAGE " + stage_label(w, s), 50, pal[5])
            text_c(fb, stages[s], 66, pal[5])
        text_c(fb, name, 100, pal[1])
        fb.blit(self.common[0 if (self.t >> 3) & 1 else 2], 56, 14, KEY)

    def draw_clear(self, fb):
        boss = is_boss(self.w, self.s)
        panel(fb, 10, 30, 108, 70, LPINK, MAROON)
        text_c(fb, "WORLD CLEAR!" if boss else "STAGE CLEAR!", 38, RED)
        if not boss:
            m = self.shards | self.saved_mask     # stage total, like the map
            for k in range(3):
                got = m & (1 << k)
                fb.blit(self.small[gfx.S_SHARD if got else gfx.S_SHARD_E], 50 + k * 10, 54, KEY)
            n = (m & 1) + ((m >> 1) & 1) + ((m >> 2) & 1)
            text_c(fb, "SHARDS %d/3" % n, 66, MAROON)
        else:
            last = self.w in (MAIN_WORLDS - 1, NWORLDS - 1)
            text_c(fb, "YOU DID IT!" if last else "NEW WORLD OPEN", 58, MAROON)
        if self.st > 40 and (self.t >> 3) & 1:
            text_c(fb, "A: CONTINUE", 84, MAROON)
