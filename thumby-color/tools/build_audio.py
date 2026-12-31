#!/usr/bin/env python3
"""Render Starpuff's sound effects to small WAV files for the Thumby Color.

    python3 thumby-color/tools/build_audio.py

Why: the firmware's ToneSoundResource is a sine wave that fades out and back
in (~9 ms) every time its pitch changes, so effects built from pitch sweeps
(changing 30 times a second) come out choppy.  Pre-rendered WAVs play with
smooth sweeps, richer pulse / triangle tones and noise, and cost no game RAM:
WaveSoundResource keeps the samples in the engine's flash scratch area.

The effect timelines come from Starpuff/audio.py (SFX), so the tone fallback
used by other backends and these WAVs stay in sync.

Outputs
  Starpuff/sfx/<name>.wav             8-bit unsigned mono, 11025 Hz (the device)
  tools/preview/audio/sfx/<name>.wav  16-bit 22050 Hz copies to listen to
  tools/preview/audio/music_<n>_before.wav / _after.wav
                                      device-like mixes of each song with the
                                      old (one sine, low level) and new (two
                                      voices, higher level) music settings,
                                      including the engine's pitch-change fade
                                      and 9-bit PWM output
"""
import math
import os
import random
import struct
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.abspath(os.path.join(HERE, "..", "Starpuff"))
SFX_DIR = os.path.join(GAME, "sfx")
PREVIEW = os.path.join(HERE, "preview", "audio")

sys.path.insert(0, GAME)
import audio  # noqa: E402  (game module; plain Python, no MicroPython imports)

RATE = 11025          # device effects (half of the engine's 22050 Hz output)
FPS = 30

# name: (timbre, glide, noise amount, noise cutoff multiplier, note decay)
#   timbre: pulse25 / square / tri / none
#   glide:  sweep smoothly between steps (otherwise each step is a note)
SOUND = {
    "jump":    ("pulse25", True, 0.0, 0, 0.0),
    "float":   ("tri", False, 0.0, 0, 0.5),
    "inhale":  ("none", True, 1.0, 6, 0.0),
    "catch":   ("square", True, 0.0, 0, 0.0),
    "spit":    ("pulse25", True, 0.25, 8, 0.0),
    "defeat":  ("pulse25", False, 0.15, 6, 0.6),
    "hurt":    ("square", True, 0.4, 5, 0.0),
    "shard":   ("pulse25", False, 0.0, 0, 0.7),
    "heal":    ("tri", False, 0.0, 0, 0.6),
    "oneup":   ("pulse25", False, 0.0, 0, 0.6),
    "door":    ("tri", False, 0.0, 0, 0.5),
    "bosshit": ("square", False, 0.5, 6, 0.6),
    "bossdie": ("square", True, 0.6, 5, 0.0),
    "move":    ("pulse25", False, 0.0, 0, 0.7),
    "ok":      ("pulse25", False, 0.0, 0, 0.5),
    "back":    ("pulse25", False, 0.0, 0, 0.5),
    "pause":   ("tri", False, 0.0, 0, 0.5),
    "thunder": ("none", False, 1.0, 3, 0.3),
    "land":    ("none", False, 1.0, 6, 0.8),
    "stomp":   ("tri", True, 0.7, 4, 0.0),
    "swim":    ("tri", True, 0.2, 10, 0.0),
    "boing":   ("tri", True, 0.0, 0, 0.0),
    "toggle":  ("pulse25", False, 0.0, 0, 0.6),
    "clink":   ("pulse25", False, 0.1, 12, 0.8),
    "crumble": ("none", False, 1.0, 4, 0.7),
}


def osc(timbre, phase, f, rate):
    """Band-limited oscillator sample (additive, harmonics below Nyquist)."""
    if timbre == "none" or f <= 0:
        return 0.0
    nmax = max(1, min(14, int((rate / 2) / f)))
    s = 0.0
    if timbre == "tri":
        for k in range(1, nmax + 1, 2):
            s += ((-1) ** ((k - 1) // 2)) * math.sin(k * phase) / (k * k)
        return s * 8 / (math.pi ** 2)
    duty = 0.25 if timbre == "pulse25" else 0.5
    for k in range(1, nmax + 1):
        a = math.sin(k * math.pi * duty) / k
        if a:
            s += a * math.cos(k * (phase - math.pi * duty))
    return s * (2 / math.pi) * (1.2 if duty == 0.25 else 1.0)


def render(name, rate):
    steps = audio.SFX[name]
    timbre, glide, noise_amt, ncut, decay = SOUND[name]
    spf = rate / FPS
    total = int(sum(d for _, d in steps) * spf)
    tail = 0 if glide else int(0.06 * rate)      # let the last note ring a little
    out = []
    phase = 0.0
    rng = random.Random(hash(name) & 0xFFFF)
    lp = 0.0
    # per-sample frequency and note-start markers
    freqs = []
    starts = set()
    pos = 0
    for i, (f, d) in enumerate(steps):
        n = int(d * spf)
        nxt = steps[i + 1][0] if i + 1 < len(steps) else f
        starts.add(pos)
        for j in range(n):
            if glide and f and nxt:
                freqs.append(f + (nxt - f) * j / n)
            else:
                freqs.append(f)
        pos += n
    freqs += [freqs[-1] if freqs else 0] * tail
    note_start = 0
    for i, f in enumerate(freqs):
        if i in starts:
            note_start = i
        phase += 2 * math.pi * f / rate
        v = osc(timbre, phase, f, rate)
        if noise_amt:
            # one-pole low-passed noise whose brightness follows the pitch
            cut = min(0.95, (f or 200) * ncut / rate) if ncut else 0.5
            lp += cut * (rng.uniform(-1, 1) - lp)
            v = v * (1 - noise_amt) + lp * noise_amt * 2.2
        # envelope: 2 ms attack; per-note decay or overall fade-out
        t_note = (i - note_start) / rate
        env = min(1.0, t_note / 0.002)
        if decay and not glide:
            env *= math.exp(-t_note * decay * 18)
        if glide:
            env *= min(1.0, (len(freqs) - i) / (0.25 * len(freqs) + 1))
        if f == 0:
            env = 0.0
        out.append(v * env)
    # gentle fade on the last 3 ms to avoid a click
    for k in range(min(len(out), int(0.003 * rate))):
        out[-1 - k] *= k / (0.003 * rate)
    peak = max(1e-6, max(abs(x) for x in out))
    return [x * 0.95 / peak for x in out]


def write_wav(path, samples, rate, bits):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(bits // 8)
        w.setframerate(rate)
        if bits == 8:
            w.writeframes(bytes(max(0, min(255, int(round(128 + 127 * s)))) for s in samples))
        else:
            w.writeframes(b"".join(struct.pack("<h", max(-32767, min(32767, int(s * 32767))))
                                   for s in samples))


# ---------------------------------------------------------------- previews
def engine_tone(notes, gain, rate=22050, fps=FPS):
    """Imitate the firmware's ToneSoundResource: sine, and every frequency
    change fades the gain to 0 and back up over 100 samples each."""
    out = []
    spf = rate / fps
    phase = 0.0
    cur_f = 0.0
    fade = 0          # 0 none, 1 down, 2 up
    ff = 0.0
    nxt = 0.0
    for f, d in notes:
        n = int(d * spf)
        g = gain if f > 0 else 0.0
        if f > 0 and f != cur_f and f != nxt:
            nxt = f
            fade, ff = 1, 0.0
        for _ in range(n):
            amp = 1.0
            if fade == 1:
                ff += 0.01
                amp = max(0.0, 1 - ff)
                if ff >= 1:
                    cur_f, fade, ff = nxt, 2, 0.0
            elif fade == 2:
                ff += 0.01
                amp = min(1.0, ff)
                if ff >= 1:
                    fade = 0
            if cur_f == 0 and nxt:
                cur_f = nxt
            phase += 2 * math.pi * cur_f / rate
            out.append(math.sin(phase) * amp * g)
    return out


def pwm9(samples):
    """The device outputs through a 512-level PWM: quantise like it does."""
    return [round((max(-1, min(1, s)) + 1) * 255.5) / 255.5 - 1 for s in samples]


def song_notes(sid, loops=2):
    mel = audio._parse(audio.SONGS[sid])
    har = audio._harmony(mel, audio.SONGS[sid][0] * 2)
    return mel * loops, har * loops


def previews():
    os.makedirs(os.path.join(PREVIEW, "sfx"), exist_ok=True)
    for sid in range(len(audio.SONGS)):
        mel, har = song_notes(sid)
        before = pwm9([s for s in engine_tone(mel, 0.18)])
        a = engine_tone(mel, audio.Audio.MELODY_VOL)
        b = engine_tone(har, audio.Audio.HARMONY_VOL)
        n = min(len(a), len(b))
        after = pwm9([a[i] + b[i] for i in range(n)])
        write_wav(os.path.join(PREVIEW, "music_%02d_before.wav" % sid), before, 22050, 16)
        write_wav(os.path.join(PREVIEW, "music_%02d_after.wav" % sid), after, 22050, 16)


def main():
    os.makedirs(SFX_DIR, exist_ok=True)
    os.makedirs(os.path.join(PREVIEW, "sfx"), exist_ok=True)
    total = 0
    for name in sorted(audio.SFX):
        dev = render(name, RATE)
        path = os.path.join(SFX_DIR, name + ".wav")
        write_wav(path, dev, RATE, 8)
        total += os.path.getsize(path)
        write_wav(os.path.join(PREVIEW, "sfx", name + ".wav"), render(name, 22050), 22050, 16)
    # the old tone version of each effect, for comparison
    for name in ("jump", "hurt", "bossdie", "boing"):
        old = pwm9(engine_tone(audio.SFX[name], 0.3))
        write_wav(os.path.join(PREVIEW, "sfx", name + "_before.wav"), old, 22050, 16)
    previews()
    print("%d effects, %d KB on the device (flash scratch: 2 MB)" % (len(audio.SFX), total // 1024))
    print("previews in", PREVIEW)


if __name__ == "__main__":
    main()
