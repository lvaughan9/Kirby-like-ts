"""Helper for authoring ASCII levels from placement code.

    from lvlgen import Grid
    g = Grid(72, 14)
    g.fill(0, 11, 14, 13, '#')      # x0, y0, x1, y1 inclusive
    g.put(1, 10, 'P')
    g.text(8, 7, '====')
    g.save('levels/w1-3.txt', header=['@sign: HELLO'])
"""


class Grid:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.rows = [["."] * w for _ in range(h)]

    def put(self, x, y, ch):
        assert 0 <= x < self.w and 0 <= y < self.h, (x, y, ch)
        self.rows[y][x] = ch

    def text(self, x, y, s):
        for i, ch in enumerate(s):
            self.put(x + i, y, ch)

    def fill(self, x0, y0, x1, y1, ch):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, ch)

    def ground(self, x0, x1, top, ch="#"):
        self.fill(x0, top, x1, self.h - 1, ch)

    def save(self, path, header=()):
        with open(path, "w") as f:
            for hline in header:
                f.write(hline + "\n")
            for r in self.rows:
                f.write("".join(r) + "\n")
