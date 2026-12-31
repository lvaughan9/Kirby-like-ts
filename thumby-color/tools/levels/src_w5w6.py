"""Generates the World 5 / World 6 stage files (levels/w5-*.txt, w6-*.txt).

    python3 tools/levels/src_w5w6.py

The .txt files are the source of truth for the build; this script is how they
were laid out and is kept so they can be regenerated after edits here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from lvlgen import Grid  # noqa: E402


def P(g, pts, ch):
    for x, y in pts:
        g.put(x, y, ch)


def out(name):
    return os.path.join(HERE, name)


# ======================================================== WORLD 5: BUBBLE REEF
# 5-1 Shallow Shoals: a beach that dives into a shallow lagoon
g = Grid(80, 16)
g.ground(0, 8, 6)
g.ground(9, 79, 14)
g.ground(18, 20, 11); g.ground(30, 34, 5); g.ground(44, 46, 10); g.ground(55, 58, 4)
g.ground(70, 79, 6)
g.put(2, 5, 'P'); g.put(5, 5, 'S')
P(g, [(12, 10), (24, 9), (40, 11), (50, 9), (63, 10)], 'k')
P(g, [(15, 13), (27, 13), (37, 13), (61, 13), (67, 13)], 'o')
P(g, [(22, 13), (48, 13), (65, 13)], 'w'); P(g, [(26, 9), (52, 9)], 'u'); g.put(32, 4, 'g')
P(g, [(79, 10), (45, 8)], 'b')
P(g, [(16, 13), (32, 1), (60, 12)], '*'); g.put(42, 12, '+')
g.put(76, 5, 'D')
P(g, [(5, 0), (40, 0), (62, 1)], 'c')
g.save(out('w5-1.txt'), ['@water: 7', '@sign: IN WATER, TAP|A TO SWIM. YOU|CAN SWIM AS|MUCH AS YOU LIKE!'])

# 5-2 Kelp Currents: current lanes, a bubble column and an opposing stream
g = Grid(96, 16)
g.ground(0, 95, 14)
g.fill(14, 0, 40, 4, '#'); g.fill(14, 11, 40, 13, '#')
for y in range(5, 11):
    g.text(15, y, '>' * 24)
g.put(30, 4, '*')                      # pocket in the corridor ceiling
g.fill(50, 5, 51, 13, '#')
for y in range(5, 14):
    g.text(46, y, '!!!')
g.fill(54, 7, 73, 8, '#')
for y in range(10, 14):
    g.text(54, y, '<' * 20)
g.put(2, 10, 'P'); g.put(4, 13, 'S')
P(g, [(60, 3), (68, 4), (84, 6)], 'j'); P(g, [(82, 9), (88, 5), (10, 6)], 'u')
P(g, [(78, 13), (90, 13)], 'w'); P(g, [(95, 3), (45, 9)], 'b')
P(g, [(64, 11), (85, 2)], '*'); g.put(47, 2, '+')
g.put(92, 13, 'D')
P(g, [(8, 8), (43, 9), (80, 9)], 'k'); P(g, [(6, 13), (77, 13), (86, 13)], 'o')
g.save(out('w5-2.txt'), ['@water: 1', '@sign: CURRENTS PUSH|YOU AROUND.|BUBBLES LIFT|YOU UP!'])

# 5-3 Sunken Grotto: all underwater, jellyfish and sea urchins
g = Grid(90, 18)
g.fill(0, 0, 89, 1, '#'); g.ground(0, 89, 16)
g.fill(12, 2, 14, 10, '#'); g.fill(20, 9, 22, 15, '#'); g.fill(28, 2, 30, 8, '#')
g.fill(36, 8, 38, 15, '#')
g.text(24, 15, '^^^^'); g.text(31, 15, '^^^^')
g.fill(43, 6, 45, 15, '#')
for y in range(6, 16):
    g.text(41, y, '!!')
g.fill(50, 2, 58, 7, '#'); g.fill(50, 12, 58, 15, '#')
g.text(62, 15, '^' * 11)
g.fill(66, 10, 68, 10, '#')
g.put(2, 15, 'P'); g.put(5, 15, 'S')
P(g, [(54, 9), (64, 6), (70, 10), (34, 4)], 'j')
P(g, [(18, 5), (33, 11), (47, 10), (78, 8), (60, 9)], 'u')
P(g, [(8, 15), (80, 15)], 'w'); g.put(89, 6, 'b')
P(g, [(13, 11), (44, 3), (71, 14)], '*'); g.put(60, 4, '+')
g.put(86, 15, 'D')
P(g, [(6, 10), (47, 12), (75, 9)], 'k'); P(g, [(10, 15), (39, 15), (82, 15)], 'o')
g.save(out('w5-3.txt'), ['@water: 0', '@sign: JELLIES STING!|SHOOT THEM|WITH STARS.'])

# 5-4 Abyss Drop: a deep vertical dive, exit at the bottom
g = Grid(26, 40)
g.fill(0, 0, 1, 39, '#'); g.fill(24, 0, 25, 39, '#')
g.ground(2, 23, 38)
g.fill(2, 4, 9, 5, '#')
g.fill(10, 9, 23, 10, '#'); g.text(14, 8, '^^^')
for y in (12, 13):
    g.text(2, y, '>' * 21)
g.fill(2, 15, 15, 16, '#')
g.fill(9, 22, 23, 23, '#'); g.text(12, 21, '^^^')
for y in (26, 27):
    g.text(3, y, '<' * 20)
g.fill(2, 29, 16, 30, '#')
for y in range(31, 38):
    g.put(22, y, '!')
g.put(3, 3, 'P'); g.put(6, 3, 'S')
P(g, [(6, 12), (18, 19), (8, 25), (19, 33)], 'j'); P(g, [(12, 6), (20, 25), (5, 19)], 'u')
g.put(23, 18, 'b')
P(g, [(22, 7), (3, 20), (4, 35)], '*'); g.put(20, 28, '+'); g.put(12, 33, '1')
g.put(19, 37, 'D')
P(g, [(4, 14), (20, 21), (8, 37)], 'k'); P(g, [(16, 37), (3, 28)], 'o')
g.save(out('w5-4.txt'), ['@water: 4', '@sign: DIVE DOWN TO|THE EXIT. MIND|THE CURRENTS!'])

# 5-B King Pincher's throne (underwater arena)
a = Grid(8, 8)
a.fill(0, 7, 7, 7, '#')
P(a, [(0, 3), (7, 4)], 'k'); a.put(6, 6, 'o')
a.put(1, 5, 'P'); a.put(5, 3, 'B')
a.save(out('w5-5.txt'), ['@boss: 4', '@water: 0'])

# ===================================================== WORLD 6: CLOCKWORK KEEP
# 6-1 Cog Courtyard: springs and conveyor belts
g = Grid(84, 16)
g.ground(0, 9, 12); g.fill(10, 4, 12, 15, '#')
g.ground(13, 30, 12); g.text(16, 12, ')' * 13)
g.ground(31, 35, 15); g.text(31, 14, '^^^^^')
g.ground(36, 50, 10); g.text(38, 10, '(' * 11)
g.ground(51, 56, 14); g.fill(57, 5, 64, 6, '#'); g.ground(57, 70, 12)
g.ground(71, 83, 9)
g.put(2, 11, 'P'); g.put(5, 11, 'S'); g.put(8, 11, 'T'); g.put(53, 13, 'T')
P(g, [(40, 9), (46, 9)], 'g'); g.put(62, 11, 's'); g.put(74, 8, 'h'); g.put(20, 11, 'w')
g.put(83, 4, 'b')
P(g, [(11, 1), (60, 4), (33, 12)], '*'); g.put(45, 6, '+')
g.put(80, 8, 'D')
P(g, [(14, 4), (40, 3), (66, 2)], 'G')
g.save(out('w6-1.txt'), ['@sign: SPRINGS LAUNCH|YOU UP HIGH!|BELTS CARRY|YOU ALONG.'])

# 6-2 Switch Station: ! blocks swap the red and blue blocks
g = Grid(88, 16)
g.ground(0, 19, 13); g.ground(31, 39, 13); g.ground(55, 87, 13)
g.ground(20, 30, 15); g.text(20, 14, '^' * 11)
g.ground(40, 54, 15); g.text(40, 14, '^' * 15)
g.fill(12, 0, 12, 12, 'x')               # red gate
g.put(8, 9, 'X')
g.text(20, 12, 'y' * 11)                 # blue bridge
g.fill(36, 0, 36, 12, 'y')               # blue gate
g.put(33, 9, 'X')
g.text(40, 10, 'xxx'); g.text(45, 8, 'yyy'); g.text(50, 10, 'xxx')
g.put(41, 6, 'X'); g.put(46, 4, 'X')
g.fill(70, 0, 70, 12, 'x'); g.fill(74, 0, 74, 12, 'y')   # red/blue airlock
g.put(64, 9, 'X'); g.put(72, 9, 'X')
g.put(2, 12, 'P'); g.put(4, 12, 'S')
P(g, [(16, 12), (58, 12)], 'g'); g.put(62, 12, 'w'); g.put(80, 12, 's')
g.put(87, 5, 'b')
P(g, [(5, 2), (25, 10), (72, 3)], '*'); g.put(60, 6, '+')
g.put(84, 12, 'D')
P(g, [(24, 2), (56, 3), (78, 2)], 'G')
g.save(out('w6-2.txt'), ['@sign: BUMP OR SHOOT|THE ! BLOCK TO|SWAP RED AND|BLUE BLOCKS.'])

# 6-3 Crumble Clock: a tower climb on crumbling blocks and springs
g = Grid(26, 36)
g.fill(0, 0, 1, 35, '#'); g.fill(24, 0, 25, 35, '#')
g.ground(2, 23, 34)
g.text(10, 30, '%%%%'); g.text(16, 27, '%%%'); g.fill(4, 24, 8, 24, '#')
g.text(12, 17, '%%%%'); g.fill(19, 14, 22, 14, '#'); g.text(9, 11, '%%%')
g.text(3, 8, '%%%%'); g.fill(12, 5, 23, 5, '#')
g.put(4, 33, 'P'); g.put(7, 33, 'S'); g.put(6, 23, 'T')
g.put(21, 13, 's'); g.put(8, 23, 'h'); g.put(15, 4, 'g')
P(g, [(23, 15), (23, 26)], 'b')
P(g, [(22, 21), (3, 12), (14, 2)], '*'); g.put(20, 12, '+')
g.put(20, 4, 'D')
P(g, [(3, 19), (17, 8)], 'G')
g.save(out('w6-3.txt'), ['@sign: CRACKED BLOCKS|CRUMBLE. KEEP|MOVING!'])

# 6-4 Gear Gauntlet: everything at once
g = Grid(110, 18)
g.ground(0, 8, 14)
g.ground(9, 26, 14); g.text(9, 14, ')' * 18)
g.ground(27, 38, 17); g.text(27, 16, '^' * 12)
g.text(29, 12, '%%'); g.text(33, 12, '%%'); g.text(37, 12, '%%')
g.ground(39, 50, 12); g.fill(49, 0, 49, 11, 'x'); g.put(45, 8, 'X')
g.ground(51, 62, 17); g.text(51, 16, '^' * 12); g.text(51, 12, 'y' * 12)
g.ground(63, 72, 12); g.fill(68, 4, 75, 5, '#')
g.ground(73, 88, 13); g.text(73, 13, '(' * 16)
g.ground(89, 96, 17); g.text(89, 16, '^' * 8); g.text(89, 11, '%' * 8)
g.ground(97, 109, 11)
g.put(2, 13, 'P'); g.put(5, 13, 'S'); g.put(66, 11, 'T')
P(g, [(18, 13), (100, 10)], 's'); P(g, [(42, 11), (103, 10)], 'g'); g.put(78, 12, 'w')
P(g, [(109, 5), (86, 4), (60, 3)], 'b'); g.put(70, 11, 'h')
P(g, [(14, 9), (72, 3), (92, 14)], '*'); g.put(44, 4, '+'); g.put(5, 8, '1')
g.put(106, 10, 'D')
P(g, [(12, 3), (55, 2), (80, 3), (100, 2)], 'G')
g.save(out('w6-4.txt'), ['@sign: THE KEEP IS|NEAR. EVERY|TRICK AT ONCE!'])

# 6-B Gearheart's clock chamber
a = Grid(8, 8)
a.fill(0, 7, 7, 7, '#')
a.text(0, 3, 'xx.yy.xx')
a.put(1, 5, 'P'); a.put(4, 2, 'B')
a.put(2, 0, 'G')
a.save(out('w6-5.txt'), ['@boss: 5'])
print('ok')
