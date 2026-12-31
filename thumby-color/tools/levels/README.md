# Level format

Stages `w1-1` and `w1-2` are converted from the original Tiled maps in
`public/level-1.json` / `level-2.json`. Every other stage is a plain-text grid
in this folder, named `wW-S.txt` (world 1-4, stage 1-3, stage 4 = boss arena).

Each character is one 16x16 tile. Lines starting with `@` are settings, lines
starting with `;` are comments. The camera shows 8x8 tiles at a time.

| Char | Meaning |
|------|---------|
| `.`  | empty sky |
| `#`  | solid block (edges and corners are picked automatically) |
| `=`  | one-way plank: you can jump up through it and stand on it |
| `^`  | spikes (put them on top of the ground); they hurt on touch |
| `"`  | decorative grass |
| `P`  | player start (exactly one) |
| `D`  | exit door; the cell is the bottom-middle of the door, so put ground under it |
| `S`  | sign; text comes from the `@sign:` lines, in order |
| `*`  | star shard (each normal stage needs exactly 3) |
| `+`  | berry (heals 2 hearts) |
| `1`  | extra life |
| `f`  | flame: hops in place |
| `h`  | hopper: flame that hops towards you |
| `g`  | guy: walks left and right |
| `w`  | walker: patrols and turns at walls and ledges |
| `b`  | bird spawner: birds fly left from here while it is near the screen |
| `M`  | moving plank (3 tiles), moves right `@range` tiles and back |
| `V`  | moving plank, moves up `@vrange` tiles and back |
| `B`  | boss (boss arenas only, with `@boss: N`) |
| `c`  | background cloud (3x2, this is its top-left) |
| `i`  | narrow background pillar (extends down to the ground) |
| `I`  | wide background pillar (2 tiles) |

Settings:

```
@sign: TEXT|NEXT LINE     one per sign, '|' breaks lines
@range: 4                 moving plank distance for M
@vrange: 3                moving plank distance for V
@boss: 0..3               makes the stage a boss arena
```

`python3 tools/build_assets.py` checks every stage: one player start, an exit
the player can reach (it assumes the player can fly, because floating allows
up to 10 jumps), and three reachable shards. It also renders previews to
`tools/preview/`. The player jumps about 1.5 tiles, and each float adds
roughly another tile.
