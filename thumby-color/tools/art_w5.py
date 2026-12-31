"""World 5 - BUBBLE REEF.  Pixel art made for this port.

Palette characters: L P R D are mapped through the world's tile / enemy
palette (see WORLDS in build_assets.py); the others are fixed colours from
art.FIXED plus COLORS below.  Enemies face LEFT (the game mirrors them).
"""
from art import Canvas, rot90, CROWN

COLORS = {
    "a": (255, 150, 60),    # puffer orange
    "e": (255, 226, 140),   # puffer belly
    "m": (236, 104, 156),   # jelly magenta
    "n": (255, 190, 222),   # jelly light
    "v": (120, 40, 110),    # jelly dark
}

# ----------------------------------------------------------------- enemies
PUFFER0 = [
    "................",
    "................",
    "................",
    "......KKKK......",
    "....KKaaaaKK....",
    "...KaaaaaaaaK.KK",
    "..KWKaaaaaaaaKaK",
    "..KWWaaaaaaaaaaK",
    ".KraaaaeeeaaaaaK",
    ".KaaeeeeeeeeaaKK",
    "..KaeeeeeeeeaK..",
    "...KKeeeeeeKK...",
    ".....KKKKKK.....",
    "................",
    "................",
    "................",
]
PUFFER1 = [
    "................",
    "................",
    "................",
    "......KKKK......",
    "....KKaaaaKK....",
    "...KaaaaaaaaK...",
    "..KWKaaaaaaaaK.K",
    "..KWWaaaaaaaaaKK",
    ".KraaaaeeeaaaaaK",
    ".KaaeeeeeeeeaaKK",
    "..KaeeeeeeeeaKaK",
    "...KKeeeeeeKK.KK",
    ".....KKKKKK.....",
    "................",
    "................",
    "................",
]
PUFFER_BIG = [
    "....K..K..K.....",
    ".K..KaaaaaK..K..",
    "..KaaaaaaaaaK...",
    "..aaaaaaaaaaaK.K",
    "KaWKaaaaaaaaaaK.",
    ".aWWaaaaaaaaaaaK",
    "Kaaaaaaaaaaaaaa.",
    ".arraaeeeeeaaaaK",
    "Kaaeeeeeeeeeeaa.",
    ".aeeeeeeeeeeeeaK",
    "Kaeeeeeeeeeeeea.",
    ".Kaeeeeeeeeeeak.".replace("k", "K"),
    "..KaeeeeeeeeaK..",
    ".K.KKeeeeeeKK.K.",
    "....K.KKKK.K....",
    "......K..K......",
]

CRAB0 = [
    "................",
    "................",
    ".DDD........DDD.",
    "DRLRD......DRLRD",
    "DRLRD.D..D.DRLRD",
    ".DRD.DWD.DWD.DRD",
    "..DD.DKD.DKD.DD.",
    "...DDDDDDDDDDD..",
    "..DRRRRRRRRRRRD.",
    ".DRRLLRRRRRLLRRD",
    ".DRRRRRRRRRRRRRD",
    "..DRRRRRRRRRRRD.",
    "...DDDDDDDDDDD..",
    "..D.D.D...D.D.D.",
    ".D.D.D.....D.D.D",
    "................",
]
CRAB1 = CRAB0[:13] + [
    ".D.D.D.....D.D.D",
    "..D.D.D...D.D.D.",
    "................",
]

FISH0 = [
    "................",
    "................",
    "................",
    "......DDDD......",
    "....DDPPPPDD....",
    "...DPPPPPPPPD.DD",
    "..DWKPPPPPPPPDRD",
    ".DPKKPPRRPPPPPRD",
    ".DRPPPPRRPPPPPRD",
    "..DPLLLLLLLLPDRD",
    "...DPLLLLLLPD.DD",
    "....DDLLLLDD....",
    "......DDDD......",
    "................",
    "................",
    "................",
]
FISH1 = [
    "................",
    "................",
    "................",
    "......DDDD......",
    "....DDPPPPDD....",
    "...DPPPPPPPPD...",
    "..DWKPPPPPPPPD.D",
    ".DPKKPPRRPPPPPDR",
    ".DRPPPPRRPPPPPRD",
    "..DPLLLLLLLLPDRD",
    "...DPLLLLLLPDDRD",
    "....DDLLLLDD..DD",
    "......DDDD......",
    "................",
    "................",
    "................",
]

JELLY0 = [
    "................",
    ".....vvvvvv.....",
    "...vvnnmmmmvv...",
    "..vnnmmmmmmmmv..",
    ".vnmmmmmmmmmmmv.",
    ".vmmKmmmmmmKmmv.",
    ".vmmKmmmmmmKmmv.",
    ".vmmmmmnnmmmmmv.",
    ".vvvvvvvvvvvvvv.",
    "..m..m..m..m....",
    "..m..m..m..m....",
    "...m..m..m..m...",
    "...m..m..m..m...",
    "..m..m..m..m....",
    "..m.....m.......",
    "................",
]
JELLY1 = [
    "................",
    "................",
    "................",
    "....vvvvvvvv....",
    "..vvnnmmmmmmvv..",
    ".vnmmmmmmmmmmmv.",
    "vmmmKmmmmmmKmmmv",
    "vmmmKmmmmmmKmmmv",
    "vvvvvvvvvvvvvvvv",
    ".m..m...m...m..m",
    "..m..m..m..m..m.",
    "..m..m..m..m..m.",
    ".m...m..m...m...",
    "................",
    "................",
    "................",
]

CLAW0 = [
    "................",
    "....DDDD........",
    "...DRRRRD.......",
    "..DRLLRRRD......",
    "..DRLRRRRRD.....",
    "..DRRRDDRRRD....",
    "..DRRD..DRRD....",
    "...DD...DRRRD...",
    "........DRRRRD..",
    ".......DRRRRRRD.",
    "......DRRRRRRD..",
    ".....DRRRRRRD...",
    "......DDDDDD....",
    "................",
    "................",
    "................",
]
CLAW1 = rot90(CLAW0)

BUBBLE = [
    "................",
    "................",
    "................",
    "......CCCC......",
    "....CC....CC....",
    "...C..WW....C...",
    "...C.W......C...",
    "..C..........C..",
    "..C..........C..",
    "...C........C...",
    "...C........C...",
    "....CC....CC....",
    "......CCCC......",
    "................",
    "................",
    "................",
]

# slots reuse the original behaviours with new art:
#   flame slot -> puffer (used by the Puffer enemy)
#   guy slot   -> crab   (g / w)
#   bird slot  -> fish   (b spawner)
ENEMY = {"flame": [PUFFER0, PUFFER1], "guy": [CRAB0, CRAB1], "bird": [FISH0, FISH1]}
# extra frames, in order (game: actors.X_* indices)
EXTRAS = [PUFFER_BIG, JELLY0, JELLY1, CLAW0, CLAW1, BUBBLE]

# ----------------------------------------------------------------- tiles
KELP_TOP = [
    "................",
    "......g.........",
    ".....gGg........",
    "....gGGg........",
    "....gGg.....g...",
    "....gGg....gGg..",
    ".....gGg...gGg..",
    "......gGg..gGg..",
    "......gGg.gGg...",
    ".....gGg..gGg...",
    "....gGg....gGg..",
    "....gGg....gGg..",
    ".....gGg...gGg..",
    "......gGg.gGg...",
    "......gGg.gGg...",
    ".....gGg..gGg...",
]
KELP = [
    "....gGg....gGg..",
    ".....gGg...gGg..",
    "......gGg..gGg..",
    "......gGg.gGg...",
    ".....gGg..gGg...",
    "....gGg....gGg..",
    "....gGg....gGg..",
    ".....gGg...gGg..",
    "......gGg.gGg...",
    "......gGg.gGg...",
    ".....gGg..gGg...",
    "....gGg....gGg..",
    "....gGg....gGg..",
    ".....gGg...gGg..",
    "......gGg..gGg..",
    "......gGg.gGg...",
]
CORAL = [
    "................",
    "................",
    "................",
    "................",
    "........D.......",
    "...D...DRD..D...",
    "..DRD..DRD.DRD..",
    "..DRD.DRLRDDRD..",
    "...DRDDRRDDRD...",
    "....DRDRRDRD....",
    ".....DRRRRD.....",
    "......DRRD......",
    "......DRRD......",
    "......DRRD......",
    ".....DRRRRD.....",
    "....DDDDDDDD....",
]
CUR_R = [
    "................",
    "..C.......C.....",
    "...C.......C....",
    "....C.......C...",
    "...C.......C....",
    "..C.......C.....",
    "................",
    "................",
    "......C.......C.",
    ".......C.......C",
    "C.......C.......",
    ".......C.......C",
    "......C.......C.",
    "................",
    "................",
    "................",
]
CUR_UP = [
    "................",
    "....CC..........",
    "...C..C.....C...",
    "...C..C....C.C..",
    "....CC......C...",
    "................",
    "..........CC....",
    ".C.......C..C...",
    "C.C......C..C...",
    ".C........CC....",
    "................",
    ".....C..........",
    "....C.C....CC...",
    ".....C....C..C..",
    "..........C..C..",
    "...........CC...",
]
TILES = {"kelp_top": KELP_TOP, "kelp": KELP, "coral": CORAL, "cur_r": CUR_R, "cur_up": CUR_UP}


# ----------------------------------------------------------------- boss
def _pincher(guard, step):
    """King Pincher, 32x32, facing left.  guard: claws raised; else clawless."""
    c = Canvas(32, 32)
    # legs
    for i, x in enumerate((7, 11, 20, 24)):
        dx = (1 if (i + step) % 2 else -1)
        c.line(x, 24, x + dx * 2, 30, "D")
        c.line(x + 1, 24, x + 1 + dx * 2, 30, "D")
    # shell
    c.ellipse(16, 20, 13, 8, "R", "D")
    c.ellipse(16, 18, 9, 4, "R")
    for x in (9, 12, 20, 23):
        c.px(x, 16, "L")
        c.px(x + 1, 16, "L")
    c.rect(10, 22, 21, 22, "D")      # mouth line
    c.px(12, 23, "W")
    c.px(19, 23, "W")
    # eye stalks + eyes
    for x in (11, 20):
        c.rect(x, 8, x + 1, 13, "D")
        c.ellipse(x + 1, 7, 3, 3, "W", "D")
        c.px(x, 7, "K")
        c.px(x, 6, "K")
    c.blit(CROWN, 8, -1)
    if guard:
        # big claws raised in front of the face
        for cx in (4, 28):
            c.ellipse(cx, 12, 5, 6, "R", "D")
            c.rect(cx - 1, 5, cx, 9, ".")
            c.px(cx - 2, 10, "L")
            c.px(cx - 2, 11, "L")
            c.line(cx, 17, 16 + (cx - 16) // 2, 20, "D")
    else:
        for cx in (5, 27):
            c.ellipse(cx, 18, 3, 2, "R", "D")
    return c.rows()


BOSS = {"size": (32, 32),
        "frames": [_pincher(True, 0), _pincher(True, 1), _pincher(False, 0), _pincher(False, 1)]}
