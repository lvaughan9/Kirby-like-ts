# Backend for the official Thumby Color firmware (TinyCircuits engine on MicroPython).
# The engine owns the display and a double-buffered RGB565 framebuf; we draw into
# engine_draw.back_fb() and engine.tick() pushes it to the screen.
# Importing engine_main (re)initialises the engine and stops all audio channels,
# so it must never be imported again after HAL() has been created.
import engine_main  # noqa: F401
import time
import engine
import engine_draw
import engine_io
import engine_audio
from engine_resources import ToneSoundResource
try:
    from engine_resources import WaveSoundResource
except ImportError:
    WaveSoundResource = None

from hal import UP, DOWN, LEFT, RIGHT, A, B, LB, RB, MENU, FPS


class HAL:
    name = "thumby-engine"

    def __init__(self):
        engine.fps_limit(FPS)
        self._map = (
            (engine_io.UP, UP), (engine_io.DOWN, DOWN), (engine_io.LEFT, LEFT),
            (engine_io.RIGHT, RIGHT), (engine_io.A, A), (engine_io.B, B),
            (engine_io.LB, LB), (engine_io.RB, RB), (engine_io.MENU, MENU),
        )
        # channels 0-1: music voices (tones); 2-3: sound effects (WAV), or
        # channel 2 as a tone if the WAV effects are missing
        self._tones = []
        self._chans = []
        self._freq = [0, 0, 0]
        for ch in (0, 1, 2):
            t = ToneSoundResource()
            t.frequency = 440
            c = engine_audio.play(t, ch, True)
            c.gain = 0.0
            self._tones.append(t)
            self._chans.append(c)
        self._load_sfx()
        self._save = None
        try:
            import engine_save
            engine_save.set_location("progress.data")
            self._save = engine_save
        except Exception:
            self._save = None

    def frame(self):
        wait = engine.time_to_next_tick()
        if wait > 1:
            time.sleep_ms(wait - 1)   # don't spin the CPU (battery)
        while not engine.tick():
            pass
        b = 0
        for btn, bit in self._map:
            if btn.is_pressed:
                b |= bit
        return engine_draw.back_fb(), b

    def _load_sfx(self):
        """Load every effect once.  WaveSoundResource copies the samples into
        the engine's flash scratch area, which is only reclaimed when the game
        restarts, so effects must never be loaded twice."""
        self._wav = {}
        self._wav_next = 0
        if WaveSoundResource is None:
            return
        try:
            import os
            names = os.listdir("sfx")
        except OSError:
            return
        for name in names:
            if name.endswith(".wav"):
                try:
                    self._wav[name[:-4]] = WaveSoundResource("sfx/" + name)
                except Exception:
                    pass

    def sfx_ready(self):
        return bool(self._wav)

    def sfx(self, name, vol):
        res = self._wav.get(name)
        if res is None:
            return
        ch = 2 + self._wav_next
        self._wav_next ^= 1
        if ch == 2:
            self._chans[2].gain = 0.0   # channel 2's fallback tone is unused
        c = engine_audio.play(res, ch, False)
        c.gain = vol

    def tone(self, ch, freq, vol):
        c = self._chans[ch]
        if freq <= 0 or vol <= 0:
            c.gain = 0.0
            self._freq[ch] = 0
            return
        if freq != self._freq[ch]:
            self._tones[ch].frequency = freq
            self._freq[ch] = freq
        c.gain = vol

    def rumble(self, v):
        engine_io.rumble(v)

    def load(self):
        if self._save:
            try:
                d = self._save.load("progress", None)
                return bytes(d) if d else None
            except Exception:
                return None
        return _file_load()

    def save(self, data):
        if self._save:
            try:
                self._save.save("progress", bytearray(data))
                return
            except Exception:
                pass
        _file_save(data)

    def shutdown(self):
        for c in self._chans:
            c.gain = 0.0
        for ch in (2, 3):
            try:
                engine_audio.stop(ch)
            except Exception:
                pass
        engine_io.rumble(0)


def _file_load():
    try:
        with open("progress.dat", "rb") as f:
            return f.read()
    except OSError:
        return None


def _file_save(data):
    try:
        with open("progress.dat", "wb") as f:
            f.write(data)
    except OSError:
        pass
