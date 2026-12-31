# Tiny tone sequencer: one music voice + one sound-effect voice, updated once per
# frame.  All tunes are original compositions for this port.

# Songs: tempo (frames per step), then notes like "C5", "F#4", "Bb4", "-" (rest),
# with an optional ":n" length in steps.
SONGS = (
    # 0 title
    (4, "E5 G5 C6:2 G5 E5 F5:2 A5 F5 D5:2 G4:2 E5 G5 C6:2 D6 C6 B5 A5 G5:4 -:2 "
        "A5 G5 F5:2 E5 D5 C5:2 E5 G5 A5:2 G5 F5 E5 D5 C5:4 -:2"),
    # 1 world 1 - cotton hills
    (4, "G4 B4 D5 B4 C5:2 E5:2 D5 B4 G4 B4 A4:4 G4 B4 D5 G5 F#5:2 E5:2 D5 C5 B4 A4 G4:4 "
        "B4 C5 D5:2 D5 E5 D5 B4 C5:2 C5 D5 C5 A4 B4 G4 A4 B4 C5:2 B4:2 A4:4 G4:4"),
    # 2 world 2 - sunset dunes
    (5, "D5 F5 A5:2 G5 F5 E5:2 C5 E5 G5:2 F5 E5 D5:4 A4 D5 F5:2 E5 D5 C5:2 A4 C5 E5:2 D5:6 "
        "F5 G5 A5:2 C6 A5 G5:2 F5 E5 D5:2 E5 F5 E5:4 D5 E5 F5:2 E5 D5 C#5:2 E5 D5:6"),
    # 3 world 3 - starlit spires
    (5, "A4 C5 E5 A5 G5 E5 C5 E5 F4 A4 C5 F5 E5 C5 A4 C5 D4 F4 A4 D5 C5 A4 F4 A4 "
        "E4 G#4 B4 E5 D5 B4 G#4 B4"),
    # 4 world 4 - frost palace
    (4, "E5 B5 G5 B5 E5 B5 G5 B5 D5 A5 F#5 A5 D5 A5 F#5 A5 C5 G5 E5 G5 C5 G5 E5 G5 "
        "B4 F#5 D#5 F#5 B4:4 -:4"),
    # 5 boss
    (3, "E4 E4 G4 E4 A4 E4 Bb4 A4 E4 E4 G4 E4 D5 C5 B4 G4 E4 E4 G4 E4 A4 E4 Bb4 A4 "
        "G4 A4 B4 C5 B4 A4 G4 F#4"),
    # 6 world map
    (6, "C5 E5 G5 E5 F5 A5 G5:2 E5 C5 D5 E5 D5:4 C5 E5 G5 E5 F5 A5 C6:2 B5 G5 A5 B5 C6:4"),
    # 7 ending
    (8, "C5 E5 G5 C6:2 B5 A5 G5:2 F5 E5 D5:2 G5:4 C5 E5 G5 C6:2 D6 E6 D6:2 C6:6"),
    # 8 stage clear (no loop)
    (3, "C5 E5 G5 C6:3 - G5 C6:6 -:4"),
    # 9 game over (no loop)
    (6, "G4 F#4 F4 E4:6 -:4"),
    # 10 world 5 - bubble reef
    (5, "F#5 A5 D6 A5 F#5 A5 B5:2 A5 F#5 E5 D5:2 E5 F#5 G5 B5 A5:4 "
        "D5 F#5 A5 F#5 E5 G5 F#5:2 E5 D5 C#5 E5 D5:4"),
    # 11 world 6 - clockwork keep (tick-tock)
    (3, "C5 - G4 - C5 - G4 - Eb5 - D5 - C5 - G4 - Ab4 - Eb5 - D5 - C5 - "
        "B4 - G4 - D5 - B4 - C5 - G4 - C5 - G4 - F5 - Eb5 - D5 - C5 - "
        "B4 - D5 - G5 - F5 - Eb5 - D5 - C5:2 -:2"),
    # 12 gearheart (true final boss)
    (3, "C4 C5 C4 C5 Eb4 Eb5 F4 F5 G4 G5 G4 G5 Ab4 G4 F4 Eb4 "
        "C4 C5 C4 C5 Bb3 Bb4 Ab3 Ab4 G3 G4 B3 B4 D4 D5 G4 G5"),
)
NO_LOOP = (8, 9)

_NOTES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def _freq(tok):
    n = _NOTES[tok[0]]
    i = 1
    if tok[i] == "#":
        n += 1
        i += 1
    elif tok[i] == "b":
        n -= 1
        i += 1
    octave = int(tok[i:])
    midi = 12 * (octave + 1) + n
    return int(440 * 2 ** ((midi - 69) / 12))


def _parse(song):
    step, text = song
    out = []
    for tok in text.split():
        mult = 1
        if ":" in tok:
            tok, m = tok.split(":")
            mult = int(m)
        f = 0 if tok == "-" else _freq(tok)
        out.append((f, step * mult))
    return out


def _sweep(f0, f1, n):
    return [(int(f0 + (f1 - f0) * i / max(1, n - 1)), 1) for i in range(n)]


def _seq(notes, d):
    return [(f, d) for f in notes]


SFX = {
    "jump": _sweep(300, 720, 5),
    "float": _seq((520, 680), 2),
    "inhale": _seq((180, 230), 1),
    "catch": _sweep(620, 200, 6),
    "spit": _sweep(950, 300, 6),
    "defeat": _seq((1200, 900, 1400, 1000), 2),
    "hurt": _sweep(420, 120, 10),
    "shard": _seq((1047, 1319, 1568, 2093), 3),
    "heal": _seq((784, 1047, 1319), 3),
    "oneup": _seq((784, 988, 1175, 1568, 1976), 3),
    "door": _seq((523, 659, 784, 1047), 3),
    "bosshit": _seq((220, 160, 260, 120), 2),
    "bossdie": _sweep(1500, 90, 40),
    "move": _seq((1200,), 2),
    "ok": _seq((900, 1400), 3),
    "back": _seq((700, 450), 3),
    "pause": _seq((700, 500, 700), 3),
    "thunder": _seq((90, 70, 110, 60, 80, 50), 3),
    "land": _seq((140,), 1),
    "stomp": _sweep(200, 60, 8),
    "swim": _sweep(260, 420, 4),
    "boing": _sweep(180, 900, 8),
    "toggle": _seq((660, 0, 990), 2),
    "clink": _seq((2200, 1800), 2),
    "crumble": _seq((120, 90, 140, 70), 2),
}


class Audio:
    MUSIC_VOL = 0.18
    SFX_VOL = 0.3

    def __init__(self, hal):
        self.hal = hal
        self.music_on = True
        self.sfx_on = True
        self._songs = {}
        self.song_id = -1
        self.song = None
        self.si = 0
        self.st = 0
        self.fx = None
        self.fi = 0
        self.ft = 0

    def play(self, sid):
        if sid == self.song_id:
            return
        self.song_id = sid
        if sid < 0:
            self.song = None
            return
        if sid not in self._songs:
            self._songs = {sid: _parse(SONGS[sid])}  # keep only one parsed song
        self.song = self._songs[sid]
        self.si = 0
        self.st = 0

    def stop(self):
        self.play(-1)

    def sfx(self, name):
        if not self.sfx_on:
            return
        self.fx = SFX[name]
        self.fi = 0
        self.ft = 0

    def update(self):
        hal = self.hal
        # music voice
        f = 0
        s = self.song
        if s is not None and self.music_on:
            if self.si >= len(s):
                if self.song_id in NO_LOOP:
                    self.song = None
                    s = None
                else:
                    self.si = 0
            if s is not None:
                f, d = s[self.si]
                self.st += 1
                if self.st >= d:
                    self.st = 0
                    self.si += 1
                # short gap at the end of each note for articulation
                elif self.st == d - 1 and d > 2:
                    f = 0
        hal.tone(0, f, self.MUSIC_VOL)
        # effect voice
        f = 0
        fx = self.fx
        if fx is not None:
            f, d = fx[self.fi]
            self.ft += 1
            if self.ft >= d:
                self.ft = 0
                self.fi += 1
                if self.fi >= len(fx):
                    self.fx = None
        hal.tone(1, f, self.SFX_VOL)

    def song_done(self):
        return self.song is None
