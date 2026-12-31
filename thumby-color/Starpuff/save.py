# Progress + settings, stored as a few bytes through the HAL.
#   0..1  b"SP"
#   2     version
#   3     settings  bit0 music, bit1 sfx, bit2 rumble
#   4     flags     bit0 game completed
#   5..20 one byte per stage (world*4 + stage): bit7 cleared, bits0-2 shards
NWORLDS = 4
NSTAGES = 4  # 3 stages + boss
VERSION = 1


class Save:
    def __init__(self, hal):
        self.hal = hal
        self.reset()
        self.exists = False
        d = hal.load()
        if d and len(d) >= 5 + NWORLDS * NSTAGES and d[0:2] == b"SP" and d[2] == VERSION:
            self.settings = d[3]
            self.flags = d[4]
            self.stages = bytearray(d[5:5 + NWORLDS * NSTAGES])
            self.exists = any(self.stages)

    def reset(self, keep_settings=False):
        if not keep_settings:
            self.settings = 7
        self.flags = 0
        self.stages = bytearray(NWORLDS * NSTAGES)
        self.exists = False

    def write(self):
        self.hal.save(b"SP" + bytes((VERSION, self.settings, self.flags)) + bytes(self.stages))

    # settings
    def opt(self, bit):
        return bool(self.settings & (1 << bit))

    def toggle(self, bit):
        self.settings ^= 1 << bit
        self.write()

    # progress
    def cleared(self, w, s):
        return bool(self.stages[w * NSTAGES + s] & 0x80)

    def shards(self, w, s):
        return self.stages[w * NSTAGES + s] & 7

    def record(self, w, s, shard_mask):
        i = w * NSTAGES + s
        self.stages[i] |= 0x80 | (shard_mask & 7)
        self.exists = True
        if w == NWORLDS - 1 and s == NSTAGES - 1:
            self.flags |= 1
        self.write()

    def world_unlocked(self, w):
        return w == 0 or self.cleared(w - 1, NSTAGES - 1)

    def unlocked(self, w, s):
        if not self.world_unlocked(w):
            return False
        return s == 0 or self.cleared(w, s - 1)

    def total_shards(self):
        n = 0
        for v in self.stages:
            n += (v & 1) + ((v >> 1) & 1) + ((v >> 2) & 1)
        return n

    def completed(self):
        return bool(self.flags & 1)

    def next_stage(self):
        """First unlocked, uncleared stage (for 'continue')."""
        for w in range(NWORLDS):
            for s in range(NSTAGES):
                if self.unlocked(w, s) and not self.cleared(w, s):
                    return w, s
        return NWORLDS - 1, NSTAGES - 1
