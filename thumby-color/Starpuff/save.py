# Progress + settings, stored as a few bytes through the HAL.
#   0..1  b"SP"
#   2     version
#   3     settings  bit0 music, bit1 sfx, bit2 rumble
#   4     flags     bit0 beat Thunderhead (world 4), bit1 beat Gearheart (world 6)
#   5..   one byte per stage, world by world: bit7 cleared, bits0-2 shards
# Version 1 saves (worlds 1-4 only) load unchanged: the new worlds append.
from wdata import WORLDS

NWORLDS = len(WORLDS)
COUNTS = tuple(len(w[2]) for w in WORLDS)          # stages per world (boss is last)
OFFSET = tuple(sum(COUNTS[:i]) for i in range(NWORLDS))
TOTAL = sum(COUNTS)
TOTAL_SHARDS = sum((n - 1) * 3 for n in COUNTS)
MAIN_WORLDS = 4          # the ending plays after world 4; worlds 5-6 are post-game
VERSION = 2


def nstages(w):
    return COUNTS[w]


def is_boss(w, s):
    return s == COUNTS[w] - 1


class Save:
    def __init__(self, hal):
        self.hal = hal
        self.reset()
        self.exists = False
        d = hal.load()
        if d and len(d) >= 21 and d[0:2] == b"SP" and d[2] in (1, VERSION):
            self.settings = d[3]
            self.flags = d[4]
            old = d[5:5 + TOTAL]
            self.stages[:len(old)] = old
            self.exists = any(self.stages)

    def reset(self, keep_settings=False):
        if not keep_settings:
            self.settings = 7
        self.flags = 0
        self.stages = bytearray(TOTAL)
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
        return bool(self.stages[OFFSET[w] + s] & 0x80)

    def shards(self, w, s):
        return self.stages[OFFSET[w] + s] & 7

    def record(self, w, s, shard_mask):
        self.stages[OFFSET[w] + s] |= 0x80 | (shard_mask & 7)
        self.exists = True
        if is_boss(w, s) and w == MAIN_WORLDS - 1:
            self.flags |= 1
        if is_boss(w, s) and w == NWORLDS - 1:
            self.flags |= 2
        self.write()

    def world_unlocked(self, w):
        return w == 0 or self.cleared(w - 1, COUNTS[w - 1] - 1)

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

    def true_completed(self):
        return bool(self.flags & 2)

    def next_stage(self):
        """First unlocked, uncleared stage (for 'continue')."""
        for w in range(NWORLDS):
            for s in range(COUNTS[w]):
                if self.unlocked(w, s) and not self.cleared(w, s):
                    return w, s
        return NWORLDS - 1, COUNTS[-1] - 1
