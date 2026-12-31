# Level format

Stages `w1-1` and `w1-2` are converted from the original Tiled maps in
`public/level-1.json` / `level-2.json`. Every other stage is a plain-text grid
in this folder, named `wW-S.txt` (world 1-4, stage 1-3, stage 4 = boss arena).

In the Bubble Reef and Clockwork Keep worlds the enemy letters draw new art:
`g`/`w` are crabs or wind-up toys, `b` spawns fish or drones, `h` is a
spring-bot. Those worlds have 4 stages plus a boss (`w5-1` to `w5-5`).
`levels/src_w5w6.py` regenerates their files.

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
| **Bubble Reef** | |
| `~`  | water (or use `@water:` to flood everything below a row) |
| `>` `<` | water current pushing right / left |
| `!`  | bubble column (pushes up) |
| `u`  | pufferfish: swims after you, puffs up into a spiky ball |
| `j`  | jellyfish: drifts and pulses; can't be inhaled, shoot it |
| `k`  | kelp (background, extends down to the floor) |
| `o`  | coral (decoration) |
| **Clockwork Keep** | |
| `)` `(` | conveyor belt moving right / left (solid) |
| `x`  | red switch block: solid at the start |
| `y`  | blue switch block: solid after one switch |
| `X`  | `!` switch: bump it from below or shoot it to swap red and blue |
| `%`  | crumbling block: breaks soon after you stand on it, then comes back |
| `T`  | spring: launches you about 7 tiles up |
| `s`  | sawblade: patrols, can't be inhaled, stars bounce off it |
| `G`  | big background gear (2x2) |

Settings:

```
@sign: TEXT|NEXT LINE     one per sign, '|' breaks lines
@range: 4                 moving plank distance for M
@vrange: 3                moving plank distance for V
@boss: 0..5               makes the stage a boss arena
@water: 7                 every open cell from row 7 down is water
```

`python3 tools/build_assets.py` checks every stage: one player start, and an
exit, shards and items the player can actually reach. The check is a search
that limits how far the player can climb (7 tiles) and travel sideways
(9 tiles) before landing again. These limits are set below the measured
physics (8.2 and 12 tiles). Water, springs, moving planks, switch blocks and
crumbling blocks count as places to rest. The builder also renders previews
to `tools/preview/`.
