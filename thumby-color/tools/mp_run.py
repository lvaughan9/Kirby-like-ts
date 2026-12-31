# Headless test runner - run with the MicroPython unix port:
#   micropython tools/mp_run.py <scenario> [outdir]
# Scenarios drive the real game code with scripted input through hal_host and
# dump PPM screenshots.  Used for automated checks; not shipped to the device.
import sys
import os

HERE = sys.argv[0].rsplit("/", 1)[0] if "/" in sys.argv[0] else "."
GAME = HERE + "/../Starpuff"
os.chdir(GAME)
sys.path.insert(0, ".")

import hal_host  # noqa: E402
import game as G  # noqa: E402
from hal import UP, DOWN, LEFT, RIGHT, A, B, MENU  # noqa: E402

scenario = sys.argv[1] if len(sys.argv) > 1 else "title"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/tmp"

hal = hal_host.HAL()
shots = {}


def shot_at(*frames):
    for f in frames:
        shots[f] = 1


def on_frame(h):
    # called before frame N+1 is produced, i.e. after frame N was drawn
    if h.frame_no in shots:
        h.screenshot("%s/%s_%04d.ppm" % (OUT, scenario, h.frame_no))


hal.on_frame = on_frame


def script(steps):
    """steps: list of (first_frame, last_frame, buttons)."""
    def f(n):
        b = 0
        for a, z, bt in steps:
            if a <= n <= z:
                b |= bt
        return b
    return f


class Rng:
    def __init__(self, s):
        self.s = s

    def next(self):
        self.s = (self.s * 1103515245 + 12345) & 0x7FFFFFFF
        return self.s


def run(first=None, args=(), frames=600, inp=None):
    hal.input = inp
    hal.max_frames = frames
    hal.frame_no = 0
    g = G.Game(hal)
    try:
        g.run(first, args)
    except SystemExit:
        pass
    return g


if scenario == "title":
    shot_at(20, 45, 70, 200)
    g = run(frames=210, inp=script([(30, 30, A), (60, 60, DOWN), (62, 62, UP), (100, 100, A)]))
    print("scene after:", type(g.scene).__name__)

elif scenario == "play11":
    shot_at(10, 60, 90, 120, 150, 180, 240, 300, 360, 420)
    steps = [(55, 400, RIGHT), (80, 80, A), (84, 84, A), (88, 88, A), (130, 170, B),
             (200, 200, B), (230, 230, A), (234, 234, A)]
    g = run(G.Play, (0, 0), frames=430, inp=script(steps))
    p = g.scene.player
    print("player px", p.x >> 4, p.y >> 4, "hp", p.hp, "state", g.scene.state, "full", p.full)

elif scenario.startswith("stage"):
    # stageWS: screenshot a stage at a few points while walking right
    w, s = int(scenario[5]), int(scenario[6])
    shot_at(60, 200, 400)
    steps = [(55, 2000, RIGHT)] + [(60 + i * 20, 60 + i * 20, A) for i in range(60)]
    g = run(G.Play, (w, s), frames=420, inp=script(steps))
    sc = g.scene
    print(type(sc).__name__, getattr(sc, "state", None))

elif scenario == "fuzz":
    # random play on every built stage; catches crashes in all code paths
    import gc
    rng = Rng(1234)
    total = 0
    import save as SV
    only_w = os.getenv("WORLDS")
    for w in range(SV.NWORLDS):
        if only_w and str(w + 1) not in only_w:
            continue
        for s in range(SV.COUNTS[w]):
            try:
                os.stat("assets/l%d%d.bin" % (w, s))
            except OSError:
                continue
            for seed in range(3):
                held = [0]

                def inp(n, held=held):
                    if n % 6 == 0:
                        r = rng.next()
                        b = 0
                        if r & 1:
                            b |= RIGHT
                        elif r & 2:
                            b |= LEFT
                        if (r >> 3) & 3 == 0:
                            b |= A
                        if (r >> 5) & 3 == 0:
                            b |= B
                        if (r >> 7) & 15 == 0:
                            b |= DOWN
                        held[0] = b
                    return held[0] | (A if n % 9 == 0 and n & 64 else 0)
                g = None          # free the previous game first, as on the device
                gc.collect()
                g = run(G.Play, (w, s), frames=900, inp=inp)
                total += 900
                g = None
                gc.collect()
            print("fuzz ok", w, s, "mem free", gc.mem_free())
    print("fuzz frames", total)

elif scenario == "screens":
    # render each remaining screen once, with some fake progress
    hal.store = b"SP" + bytes((1, 7, 0)) + bytes((0x87, 0x83, 0x81, 0x80, 0x85, 0x80, 0, 0) + (0,) * 8)
    for name, cls, args, n, keys in (
            ("options", G.Options, (), 10, {}),
            ("map1", G.WorldMap, (0, 3), 10, {}),
            ("map2", G.WorldMap, (1, 2), 10, {}),
            ("clear", G.Play, (0, 0), 80, {}),
            ("gameover", G.GameOver, (0, 0), 40, {}),
            ("ending", G.Ending, (), 30, {}),
            ("theend", G.TheEnd, (), 70, {}),
            ("boss2", G.Play, (1, 3), 160, {}),
            ("boss4", G.Play, (3, 3), 160, {}),
            ("w3", G.Play, (2, 0), 70, {}),
            ("w4", G.Play, (3, 2), 70, {}),
            ("map5", G.WorldMap, (4, 2), 10, {}),
            ("map6", G.WorldMap, (5, 0), 10, {}),
            ("trueend", G.TheEnd, (True,), 70, {}),
            ("trueending", G.Ending, (True,), 30, {}),
            ("title2", G.Title, (), 30, {})):
        if name == "map5":
            # v2 save: worlds 1-4 cleared, world 5 half done, both endings seen
            hal.store = (b"SP" + bytes((2, 7, 3)) + bytes((0x87,) * 16)
                         + bytes((0x87, 0x83, 0, 0, 0, 0, 0, 0, 0, 0)))
        shots.clear()
        shot_at(n)
        hal.frame_no = 0
        hal.max_frames = n + 1
        g = G.Game(hal)
        if name == "clear":
            def inp(f, g=g):
                sc = g.scene
                if f == 50 and isinstance(sc, G.Play):
                    sc.shards = 5
                    sc.clear()
                return 0
            hal.input = inp
        else:
            hal.input = lambda f: 0
        scenario = name
        try:
            g.run(cls, args)
        except SystemExit:
            pass
    print("screens done")

elif scenario.startswith("path"):
    # path bot: BFS over tiles from start to exit, then steer the player along
    # the route with real input (invulnerable, so it checks the route itself).
    only = scenario[4:]
    results = []
    import save as SV
    for w in range(SV.NWORLDS):
        for st in range(SV.COUNTS[w] - 1):
            if only and only != "%d%d" % (w, st):
                continue
            g_ref = [None]

            class G3(G.Game):
                def __init__(self, hal):
                    G.Game.__init__(self, hal)
                    g_ref[0] = self
            route = {}

            def plan(sc):
                # route computed by build_assets.py (air-budget BFS)
                path = []
                with open("../tools/preview/route-%d%d.txt" % (sc.w, sc.s)) as f:
                    for ln in f:
                        a, b2 = ln.split()
                        path.append((int(a), int(b2)))
                return path

            def inp(n):
                sc = g_ref[0].scene if g_ref[0] else None
                if not isinstance(sc, G.Play):
                    return A if n % 20 == 0 else 0
                if sc.state != 1:
                    return A if n % 15 == 0 else 0
                p = sc.player
                if "path" not in route or route.get("sc") is not sc:
                    route["path"] = plan(sc)
                    route["sc"] = sc
                    route["i"] = 0
                path = route["path"]
                cx, cy = p.cx(), p.cy()
                cur = (cx >> 4, cy >> 4)
                i = route["i"]
                best = None
                for j in range(max(0, i - 12), min(len(path), i + 8)):
                    d = abs(path[j][0] - cur[0]) + abs(path[j][1] - cur[1])
                    if best is None or d < best or (d == best and j > i):
                        best = d
                        route["i"] = j
                i = route["i"]
                tgt = path[min(len(path) - 1, i + 2)]
                b = 0
                tx = (tgt[0] << 4) + 8
                ty = (tgt[1] << 4) + 8
                if tx > cx + 2:
                    b |= RIGHT
                elif tx < cx - 2:
                    b |= LEFT
                want_up = (ty < cy - 4 or (p.wall and p.ground)
                           or (not p.ground and ty <= cy and p.vy > 30))
                # tap A (needs a release in between) near the top of each hop
                if want_up and not route.get("held") and (p.ground or p.vy > -12):
                    b |= A
                    route["held"] = True
                else:
                    route["held"] = False
                return b
            log = {"deaths": 0, "dead": False}

            def watch(h):
                sc = g_ref[0].scene if g_ref[0] else None
                if isinstance(sc, G.Play):
                    p = sc.player
                    if not p.dead:
                        p.inv = 4
                    if p.dead and not log["dead"]:
                        log["deaths"] += 1
                    log["dead"] = p.dead
                    if sc.state == 4:
                        raise SystemExit
                    if os.getenv("PATHTRACE") and h.frame_no % 10 == 0 and 300 < h.frame_no < 700:
                        print("  f", h.frame_no, "xy", p.x, p.y, "v", p.vx, p.vy, "g", p.ground,
                              "j", p.jumps, "in", h.input(h.frame_no) if False else "", "st", sc.state)
            hal.on_frame = watch
            hal.input = inp
            hal.frame_no = 0
            hal.max_frames = 6000
            g = G3(hal)
            g.lives = 9
            try:
                g.run(G.Play, (w, st))
            except SystemExit:
                pass
            sc = g.scene
            ok = isinstance(sc, G.Play) and sc.state == 4
            results.append(ok)
            print("path %d-%d %s frames=%d deaths=%d" % (w + 1, st + 1, "CLEARED" if ok else "FAILED",
                                                     hal.frame_no, log["deaths"]))
            if not ok and isinstance(sc, G.Play):
                p = sc.player
                pth = route.get("path", [])
                i = route.get("i", 0)
                print("   stuck at px", p.cx(), p.cy(), "cell", (p.cx() >> 4, p.cy() >> 4), "route",
                      i, "/", len(pth), "next", pth[i:i + 5], "ground", p.ground, "jumps", p.jumps)
                hal.screenshot("%s/stuck_%d%d.ppm" % (OUT, w, st))
    print("all cleared" if all(results) else "SOME FAILED")

elif scenario == "menus":
    # walk through every menu screen
    shot_at(5, 40, 80, 120, 160, 200, 260, 330, 400, 460)
    steps = [
        (10, 10, A),            # title -> menu
        (20, 20, DOWN), (22, 22, DOWN),  # options
        (30, 30, A),            # open options
        (50, 50, A),            # toggle music
        (52, 52, A),            # toggle back
        (60, 60, DOWN), (62, 62, DOWN), (64, 64, DOWN), (66, 66, DOWN),  # BACK
        (70, 70, A),
        (90, 90, A),            # title -> menu
        (95, 95, UP), (97, 97, UP),   # QUIT -> CREDITS
        (99, 99, A),            # credits
        (190, 190, B),          # leave credits
        (210, 210, A), (215, 215, A),  # new game -> play 1-1
        (300, 300, MENU),       # pause
        (340, 340, DOWN), (342, 342, DOWN), (350, 350, A),  # exit to map
        (420, 420, RIGHT), (430, 430, DOWN),
    ]
    g = run(frames=470, inp=script(steps))
    print("scene:", type(g.scene).__name__)

elif scenario.startswith("boss"):
    # auto-play a boss fight (no cheats): dodge, inhale helpers, spit at boss
    w = int(scenario[4])
    shot_at(60, 300, 700, 1100, 1500, 1900)
    g_ref = [None]

    def inp(n):
        sc = g_ref[0].scene if g_ref[0] else None
        if not isinstance(sc, G.Play) or sc.state != 1:
            return A if n % 20 == 0 else 0
        p = sc.player
        px, py = p.cx(), p.cy()
        b = 0
        for d in sc.doors:
            return RIGHT if d.x + 8 > px else LEFT
        boss = sc.boss
        if boss is None:
            return 0
        bx, by = boss.cx(), boss.cy()
        l, t, r, bb = boss.box()
        # dodge: boss close and at our height -> fly over it
        close = abs(bx - px) < (r - l) // 2 + 20 and t - 6 < py < bb + 10
        threat = False
        for e in sc.enemies:
            if not e.inhalable:
                el, et, er, eb = e.box()
                if el - 10 < px < er + 10 and et < py + 30:
                    threat = True
        if p.full and boss.idx >= 4 and abs(bx - px) <= 18:
            return (LEFT if (px < 64) == (bx > px) else RIGHT) | (A if n % 6 == 0 else 0)
        if p.full and not threat and abs(bx - px) > 18 and boss.idx >= 4:
            # line up a shot: get some distance, drop to the boss's height
            side = 1 if px >= bx else -1
            tx = bx + side * 48
            tx = max(10, min(118, tx))
            guard = getattr(boss, "guarding", None)
            if guard is not None and guard():
                return (RIGHT if tx > px + 3 else LEFT if tx < px - 3 else 0)
            want = 1 if bx > px else -1
            if abs(tx - px) > 6 and abs(bx - px) < 40:
                return RIGHT if tx > px else LEFT
            if p.face != want:
                return RIGHT if want > 0 else LEFT
            if t - 2 < py < bb + 4 and boss.ground:
                return B if n % 3 == 0 else 0
            if py >= bb + 4 and n % 6 == 0:
                return A
            return 0
        if close or threat:
            if threat and not close:
                b |= LEFT if (n // 60) & 1 else RIGHT
            else:
                b |= RIGHT if px < 64 else LEFT
            if n % 5 == 0:
                b |= A
            return b
        if p.full:
            want = 1 if bx > px else -1
            if p.face != want:
                return RIGHT if want > 0 else LEFT
            if t - 8 < py < bb + 8:
                return B if n % 3 == 0 else 0
            if py > bb and n % 6 == 0:
                return A
            return 0
        tgt = None
        best = 999
        for e in sc.enemies:
            if e.inhalable:
                d = abs(e.cx() - px) + abs(e.cy() - py)
                if d < best:
                    best = d
                    tgt = e
        if tgt is None:
            return (RIGHT if px < 64 else LEFT) if n % 40 < 10 else 0
        d = tgt.cx() - px
        want = 1 if d > 0 else -1
        if p.face != want or abs(d) > 34:
            b |= RIGHT if want > 0 else LEFT
        if abs(d) < 44 and abs(tgt.cy() - py) < 14:
            b |= B
        elif tgt.cy() < py - 12 and n % 6 == 0:
            b |= A
        return b

    if "STARLOG" in (os.getenv("MPDEBUG") or ""):
        import actors
        _up = actors.Star.update

        def _logged(self, gg):
            _up(self, gg)
            if not self.alive:
                bb = gg.boss
                print("star end", self.x, self.y, "life", self.life, "boss",
                      bb.box() if bb else None, "player", gg.player.box(), "full", gg.player.full)
        actors.Star.update = _logged

    class G2(G.Game):
        def __init__(self, hal):
            G.Game.__init__(self, hal)
            g_ref[0] = self
    log = {"minhp": 99, "deaths": 0, "spits": 0, "catches": 0, "cleared": 0}
    prev = {"dead": False, "full": False}

    invuln = "INVULN" in (os.getenv("MPDEBUG") or "")

    def watch(h):
        on_frame(h)
        sc = g_ref[0].scene if g_ref[0] else None
        if isinstance(sc, G.Play):
            if invuln and not sc.player.dead:
                sc.player.inv = 4
            if os.getenv("ENTTRACE") and h.frame_no % 400 == 0:
                print("  f", h.frame_no, "hp", sc.boss_ref.hp if sc.boss_ref else "-", "boss st",
                      sc.boss.state if sc.boss else "-", "p", sc.player.cx(), sc.player.cy(), "full", sc.player.full,
                      [(type(e).__name__, e.cx() if hasattr(e, "cx") else e.x, e.cy() if hasattr(e, "cy") else 0) for e in sc.enemies])
            # ASSIST: with a full mouth, stand at floor level beside the boss
            if "ASSIST" in (os.getenv("MPDEBUG") or "") and sc.player.full and sc.boss and sc.boss.ground:
                bb = sc.boss
                side = 1 if bb.cx() < 64 else -1
                pl = sc.player
                pl.x = (bb.cx() + side * 44 - 8) << 4
                pl.y = (112 - 16) << 4
                pl.vy = 0
                pl.face = -side
            elif ("ASSIST" in (os.getenv("MPDEBUG") or "") and not sc.player.full and sc.boss
                  and h.frame_no % 60 == 0):
                pl = sc.player
                gs = [e for e in sc.enemies if e.inhalable and e.ground]
                if gs:
                    e = gs[0]
                    side = -1 if e.cx() > 64 else 1
                    pl.x = (e.cx() + side * 24 - 8) << 4
                    pl.y = (e.cy() - 10) << 4
                    pl.face = -side
            if sc.boss_ref:
                log["minhp"] = min(log["minhp"], sc.boss_ref.hp)
            p = sc.player
            if p.dead and not prev["dead"]:
                log["deaths"] += 1
            if p.full and not prev["full"]:
                log["catches"] += 1
            if prev["full"] and not p.full:
                log["spits"] += 1
            if sc.state == 4:
                log["cleared"] = 1
                if "FULL" not in (os.getenv("MPDEBUG") or ""):
                    raise SystemExit
            prev["dead"] = p.dead
            prev["full"] = p.full
        elif sc is not None and log["cleared"]:
            n = type(sc).__name__
            if n not in log.setdefault("after", []):
                log["after"].append(n)
    hal.on_frame = watch
    hal.input = inp
    hal.max_frames = int(sys.argv[3]) if len(sys.argv) > 3 else 6000
    g = G2(hal)
    g.lives = 9
    deaths = [0]
    try:
        import save as SV
        g.run(G.Play, (w, SV.COUNTS[w] - 1))
    except SystemExit:
        pass
    sc = g.scene
    print("boss", w, "ended in", type(sc).__name__, "frame", hal.frame_no,
          "boss hp", sc.boss_ref.hp if isinstance(sc, G.Play) and sc.boss_ref else "-",
          "lives left", g.lives, log)
