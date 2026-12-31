"""Extra pixel art for the Thumby Color port (new art made for this port).

The original sprite sheet (public/kirby-like.png) is reused as-is; everything
here is additional art needed for menus, collectibles, hazards and bosses.

Legend:
  .  transparent
  L P R D   the four colours of the original sheet (recoloured per world)
  K W Y O G g r S B b C   fixed colours (see FIXED below)
"""

BASE = {
    "L": (247, 215, 219),
    "P": (252, 146, 163),
    "R": (232, 75, 106),
    "D": (142, 20, 56),
}

FIXED = {
    "K": (40, 16, 32),     # outline
    "W": (255, 255, 255),
    "Y": (255, 214, 72),   # gold
    "O": (240, 140, 40),   # orange
    "G": (96, 196, 96),    # green
    "g": (40, 120, 56),    # dark green
    "r": (224, 44, 68),    # red
    "S": (112, 100, 120),  # grey
    "B": (84, 156, 240),   # blue
    "b": (36, 72, 168),    # dark blue
    "C": (196, 240, 255),  # pale cyan
}

# 16x16 tile appended to the level tileset (index 90). Lower half only.
SPIKES = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "...DD.......DD..",
    "...DD.......DD..",
    "..DLRD.....DLRD.",
    "..DLRD.....DLRD.",
    ".DLLRRD...DLLRRD",
    ".DLLRRD...DLLRRD",
    "DLLLRRRD.DLLLRRR",
    "DDDDDDDDDDDDDDDD",
]

# 8x8 sprites (fixed colours unless noted)
SMALL = {
    "shard0": [
        "...KK...",
        "..KYYK..",
        "KKKYYKKK",
        "KYYWYYYK",
        ".KYYYYK.",
        ".KYYYYK.",
        "KYYKKYYK",
        "KKK..KKK",
    ],
    "shard1": [
        "...KK...",
        "..KWYK..",
        "KKKYYKKK",
        "KYYYYWYK",
        ".KYYYYK.",
        ".KYWYYK.",
        "KYYKKYYK",
        "KKK..KKK",
    ],
    "shard_empty": [
        "...KK...",
        "..KSSK..",
        "KKKSSKKK",
        "KSSSSSSK",
        ".KSSSSK.",
        ".KSSSSK.",
        "KSSKKSSK",
        "KKK..KKK",
    ],
    "berry": [
        "....gG..",
        "...gG...",
        ".KKKKK..",
        "KrWrrrK.",
        "KWrrrrK.",
        "KrrrrrK.",
        ".KrrrK..",
        "..KKK...",
    ],
    "oneup": [
        "..DDDD..",
        ".DPPPPD.",
        "DPPDPDPD",
        "DPPDPDPD",
        "DRPPPPRD",
        "DPPDDPPD",
        ".DPPPPD.",
        "..DDDD..",
    ],
    "heart": [
        ".KK.KK..",
        "KrrKrrK.",
        "KrWrrrK.",
        "KrrrrrK.",
        ".KrrrK..",
        "..KrK...",
        "...K....",
        "........",
    ],
    "heart_empty": [
        ".KK.KK..",
        "KSSKSSK.",
        "KSSSSSK.",
        "KSSSSSK.",
        ".KSSSK..",
        "..KSK...",
        "...K....",
        "........",
    ],
    "cursor": [
        "K.......",
        "KKK.....",
        "KYYK....",
        "KYYYKK..",
        "KYYYKK..",
        "KYYK....",
        "KKK.....",
        "K.......",
    ],
    "lock": [
        "..KKK...",
        ".KS.SK..",
        ".KS.SK..",
        "KKKKKKK.",
        "KYYYYYK.",
        "KYYKYYK.",
        "KYYYYYK.",
        "KKKKKKK.",
    ],
    "check": [
        "........",
        "......KK",
        ".....KGK",
        "KK..KGK.",
        "KGK.KGK.",
        ".KGKGK..",
        "..KGK...",
        "...K....",
    ],
    "drop": [
        "...K....",
        "...K....",
        "..KBK...",
        "..KBK...",
        ".KBCBK..",
        ".KBBBK..",
        "..KKK...",
        "........",
    ],
    "spark0": [
        "...KK...",
        "..KOOK..",
        ".KOYYOK.",
        "KOYWWYOK",
        "KOYWWYOK",
        ".KOYYOK.",
        "..KOOK..",
        "...KK...",
    ],
    "spark1": [
        "...KK...",
        "..KYYK..",
        ".KYOOYK.",
        "KYOWWOYK",
        "KYOWWOYK",
        ".KYOOYK.",
        "..KYYK..",
        "...KK...",
    ],
    "skull": [
        ".KKKKK..",
        "KWWWWWK.",
        "KWKWKWK.",
        "KWKWKWK.",
        "KWWWWWK.",
        ".KWKWK..",
        ".KKKKK..",
        "........",
    ],
    "boss_icon": [
        "K..KK..K",
        "KYKYYKYK",
        "KYYYYYYK",
        "KYrYYrYK",
        "KYYYYYYK",
        "KKKKKKKK",
        "........",
        "........",
    ],
}

SMALL_ORDER = [
    "shard0", "shard1", "berry", "oneup", "heart", "heart_empty", "cursor",
    "lock", "check", "drop", "spark0", "spark1", "skull", "boss_icon",
    "shard_empty",
]

CROWN = [
    "................",
    "..K....KK....K..",
    ".KYK..KYYK..KYK.",
    ".KYYK.KYYK.KYYK.",
    ".KYYYKYrYYKYYYK.",
    ".KYYYYYYYYYYYYK.",
    ".KKKKKKKKKKKKKK.",
    "................",
]

# Face drawn over the 48x32 storm-cloud boss (made from cloud tiles 45-47/54-56)
CLOUD_FACE_CALM = [
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "....................KK.......KK.................",
    "...................KWWK.....KWWK................",
    "...................KWKK.....KWKK................",
    "...................KWKK.....KWKK................",
    "....................KK.......KK.................",
    "................................................",
    "........................KKK.....................",
    ".......................K...K....................",
    "................................................",
]

CLOUD_FACE_ANGRY = [
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
    "..................K............K................",
    "...................KK........KK.................",
    "....................KK.......KK.................",
    "...................KWWK.....KWWK................",
    "...................KWKK.....KWKK................",
    "...................KWKK.....KWKK................",
    "....................KK.......KK.................",
    "................................................",
    ".......................KKKKK....................",
    "......................KrrrrrK...................",
    ".......................KKKKK....................",
]
