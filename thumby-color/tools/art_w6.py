"""World 6 - CLOCKWORK KEEP.  Pixel art made for this port.

Palette characters: L P R D are mapped through the world's tile / enemy
palette; the others are fixed colours (art.FIXED plus COLORS below).
Enemies face LEFT (the game mirrors them).
"""
import math

from art import Canvas, gear_rows, CROWN

COLORS = {
    "q": (150, 24, 40),     # dark red
    "n": (24, 50, 140),     # dark blue
    "t": (200, 150, 70),    # brass
    "u": (120, 84, 40),     # dark brass
    "z": (180, 190, 200),   # steel light
}

# ----------------------------------------------------------------- enemies
TOY0 = [
    ".....DDDDD......",
    "....DrrrrrD.....",
    "....DrrrrrD.....",
    "...DDDDDDDDD....",
    "...DLLLLLLLD....",
    "...DLKLLLKLD.DD.",
    "...DLLLLLLLD.DYD",
    "....DDDDDDD.DYYD",
    "...DPPPPPPPDDYD.",
    "..DPPYPPPPPPDDD.",
    "..DPPYPPPPPPD...",
    "...DPPPPPPPD....",
    "....DDD.DDD.....",
    "....DKD.DKD.....",
    "....DDD..DDD....",
    ".........DKD....",
]
TOY1 = TOY0[:12] + [
    "....DDD.DDD.....",
    "....DKD.DKD.....",
    "...DDD..DDD.....",
    "...DKD..........",
]

DRONE0 = [
    ".SSSSSS..SSSSSS.",
    ".......DD.......",
    ".......DD.......",
    ".....DDDDDD.....",
    "...DDPPPPPPDD...",
    "..DPPPPPPPPPPD..",
    ".DPWWKPPPPPPPPD.",
    ".DPWKKPPPPPPPPD.",
    ".DPPPPPPPPPPPPD.",
    ".DrrrrrrrrrrrrD.",
    "..DPPPPPPPPPPD..",
    "...DDPPPPPPDD...",
    ".....DDDDDD.....",
    "......D..D......",
    ".....DY..YD.....",
    "................",
]
DRONE1 = ["....SSSSSSSS...."] + DRONE0[1:]

BOING0 = [
    "................",
    "...DDDDDDDDDD...",
    "..DttttttttttD..",
    "..DtWWttttttuD..",
    "..DtWKtttWKtuD..",
    "..DtWKtttWKtuD..",
    "..DttttttttttD..",
    "..DtttDDDDtttD..",
    "...DDDDDDDDDD...",
    ".....SSSSSS.....",
    "......D..D......",
    ".....SSSSSS.....",
    "......D..D......",
    ".....SSSSSS.....",
    "....DDDDDDDD....",
    "................",
]
BOING1 = ["................", "................"] + BOING0[1:9] + [
    ".....SSSSSS.....",
    ".....SSSSSS.....",
    ".....SSSSSS.....",
    "....DDDDDDDD....",
    "................",
    "................",
]

SAW0 = gear_rows(16, 7.6, 5.2, 8, 0.0, "S", "D", hole_r=1.6, hole="K", hi="z", sharp=True)
SAW1 = gear_rows(16, 7.6, 5.2, 8, math.pi / 8, "S", "D", hole_r=1.6, hole="K", hi="z", sharp=True)

SPRING0 = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "..KKKKKKKKKKKK..",
    "..KrrrrrrrrrrK..",
    "..KKKKKKKKKKKK..",
    "....S......S....",
    ".....S....S.....",
    "....S......S....",
    ".....S....S.....",
    "..KKKKKKKKKKKK..",
    "..KSSSSSSSSSSK..",
]
SPRING1 = ["................"] * 10 + [
    "..KKKKKKKKKKKK..",
    "..KrrrrrrrrrrK..",
    "..KKKKKKKKKKKK..",
    "....SSSSSSSS....",
    "..KKKKKKKKKKKK..",
    "..KSSSSSSSSSSK..",
]


def _toggle(fill, dark, on):
    if not on:
        rows = []
        for y in range(16):
            r = ""
            for x in range(16):
                edge = x in (0, 15) or y in (0, 15)
                r += fill if edge and (x + y) % 2 == 0 else "."
            rows.append(r)
        return rows
    rows = ["K" * 16, "K" + "W" * 14 + "K"]
    for y in range(2, 13):
        r = "KW"
        for x in range(2, 14):
            ring = 4 <= x <= 11 and 4 <= y <= 11 and (x in (4, 11) or y in (4, 11))
            r += "W" if ring else fill
        rows.append(r + dark + "K")
    rows.append("KW" + dark * 13 + "K")
    rows.append("K" + dark * 14 + "K")
    rows.append("K" * 16)
    return rows


TOG_A_ON = _toggle("r", "q", True)
TOG_A_OFF = _toggle("r", "q", False)
TOG_B_ON = _toggle("B", "n", True)
TOG_B_OFF = _toggle("B", "n", False)

CRUMBLE0 = [
    "DDDDDDDDDDDDDDDD",
    "DLLLLLLDLLLLLLLD",
    "DLPPPPPDLPPPPPPD",
    "DLPPPPPDLPPPPPPD",
    "DDDDDDDDDDDDDDDD",
    "DLLLDLLLLLLLDLLD",
    "DPPPDLPPPPPPDLPD",
    "DPPPDLPPPPPPDLPD",
    "DDDDDDDDDDDDDDDD",
    "DLLLLLLDLLLLLLLD",
    "DLPPPPPDLPPPPPPD",
    "DLPPPPPDLPPPPPPD",
    "DDDDDDDDDDDDDDDD",
    "DLLLDLLLLLLLDLLD",
    "DPPPDLPPPPPPDLPD",
    "DDDDDDDDDDDDDDDD",
]
CRUMBLE1 = [
    "DDDDDDDDDDDDDDDD",
    "DLLLLLLDLLDLLLLD",
    "DLPPPPPDLPPDPPPD",
    "DLPPDPPDLPDPPPPD",
    "DDDDDDDDDDDDDDDD",
    "DLLLDLLLDLLLDLLD",
    "DPPPDLPPPDPPDLPD",
    "DPPPDLPPPPDPDLPD",
    "DDDDDDDDDDDDDDDD",
    "DLLLDLLDLLLLLDLD",
    "DLPPPDPDLPPPDPPD",
    "DLPPPPDDLPPDPPPD",
    "DDDDDDDDDDDDDDDD",
    "DLLLDLLLDLLLDLLD",
    "DPPPDLPPPDPPDLPD",
    "DDDDDDDDDDDDDDDD",
]


def _switch(fill, dark):
    rows = ["YYYYYYYYYYYYYYYY", "YuuuuuuuuuuuuuuY"]
    for y in range(2, 14):
        r = "Yu"
        for x in range(2, 14):
            bang = x in (7, 8) and (3 <= y <= 9 or 11 <= y <= 12)
            r += "W" if bang else fill
        rows.append(r + "uY")
    rows.append("Yu" + dark * 12 + "uY")
    rows.append("YYYYYYYYYYYYYYYY")
    return rows


SWITCH_A = _switch("r", "q")
SWITCH_B = _switch("B", "n")

GEAR0 = gear_rows(16, 6.5, 4.6, 6, 0.0, "t", "u", hole_r=1.5, hole="K", hi="Y")
GEAR1 = gear_rows(16, 6.5, 4.6, 6, math.pi / 6, "t", "u", hole_r=1.5, hole="K", hi="Y")

# slots: flame -> boing (hopper), guy -> wind-up toy (g / w), bird -> drone (b)
ENEMY = {"flame": [BOING0, BOING1], "guy": [TOY0, TOY1], "bird": [DRONE0, DRONE1]}
EXTRAS = [SAW0, SAW1, SPRING0, SPRING1, TOG_A_ON, TOG_A_OFF, TOG_B_ON, TOG_B_OFF,
          CRUMBLE0, CRUMBLE1, SWITCH_A, SWITCH_B, GEAR0, GEAR1]

# ----------------------------------------------------------------- tiles
CONVEYOR = [
    "KKKKKKKKKKKKKKKK",
    "zzYzzzzzzYzzzzzz",
    "zzzYzzzzzzYzzzzz",
    "zzYzzzzzzYzzzzzz",
    "KKKKKKKKKKKKKKKK",
    "DPPPPPPPPPPPPPPD",
    "DPKKKPPPPPPKKKPD",
    "DKSSSKPPPPKSSSKD",
    "DKSKSKPPPPKSKSKD",
    "DKSSSKPPPPKSSSKD",
    "DPKKKPPPPPPKKKPD",
    "DPPPPPPPPPPPPPPD",
    "DLLLLLLLLLLLLLLD",
    "DPPPPPPPPPPPPPPD",
    "DPPPPPPPPPPPPPPD",
    "DDDDDDDDDDDDDDDD",
]
_BIG = gear_rows(32, 15.0, 12.0, 10, 0.2, "P", "D", hole_r=4.0, hole="D", hi="L")
TILES = {
    "conveyor": CONVEYOR,
    "gear_tl": [r[:16] for r in _BIG[:16]],
    "gear_tr": [r[16:] for r in _BIG[:16]],
    "gear_bl": [r[:16] for r in _BIG[16:]],
    "gear_br": [r[16:] for r in _BIG[16:]],
}


# ----------------------------------------------------------------- boss
def _gearheart(step, wind):
    """Gearheart, 32x40, facing left: a clock-faced wind-up knight."""
    c = Canvas(32, 40)
    # wind-up key on the back (right side when facing left)
    kx = 27
    c.rect(24, 18, kx, 19, "u")
    if wind:
        c.rect(kx, 13 + step * 2, kx + 3, 24 - step * 2, "t", "u")
    else:
        c.rect(kx - 1, 15, kx + 3, 22, "t", "u")
    # legs
    for i, x in enumerate((9, 18)):
        lift = 2 if (i + step) % 2 else 0
        c.rect(x, 31 - lift, x + 4, 37 - lift, "S", "D")
        c.rect(x - 1, 37 - lift, x + 5, 39 - lift, "D")
    # body
    c.rect(6, 22, 25, 32, "P", "D")
    c.rect(8, 24, 23, 26, "R")
    c.rect(8, 28, 23, 29, "R")
    # arms
    c.rect(1, 22, 5, 30, "S", "D")
    c.rect(26, 22, 28, 28, "S", "D")
    # clock-face head
    c.ellipse(15.5, 13, 11, 10, "W", "D")
    c.ellipse(15.5, 13, 8, 7, "W", "z")
    for a in range(12):
        ang = a * math.pi / 6
        c.px(int(15.5 + 6.5 * math.cos(ang)), int(13 + 6 * math.sin(ang)), "K")
    hand = (step + (2 if wind else 0)) % 4
    tip = ((15, 7), (21, 13), (15, 19), (9, 13))[hand]
    c.line(15, 13, tip[0], tip[1], "r")
    c.line(15, 13, 12, 11, "K")
    c.px(15, 13, "K")
    # angry eyes over the face
    c.rect(9, 9, 11, 10, "K")
    c.rect(19, 9, 21, 10, "K")
    c.blit(CROWN, 8, -2)
    return c.rows()


BOSS = {"size": (32, 40),
        "frames": [_gearheart(0, False), _gearheart(1, False), _gearheart(0, True), _gearheart(1, True)]}
