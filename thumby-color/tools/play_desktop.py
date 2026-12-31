#!/usr/bin/env python3
"""Play Starpuff on a desktop computer (CPython + pygame), no device needed.

    python3 thumby-color/tools/play_desktop.py [--scale 4] [--mute]

Keys:  arrows = D-pad   X / Space = A (jump/float)   Z = B (inhale/spit)
       Enter / Esc = MENU   Q / W = LB / RB

The game code is the same code that runs on the Thumby Color.  MicroPython's
`framebuf` module is replaced with a small pure-Python stand-in (below); the
8x8 font is MicroPython's font_petme128_8x8 (MIT, (c) 2013-2014 Damien P. George).
"""
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(HERE, "..", "Starpuff")

FONT = bytes.fromhex(
    "00000000000000000000004f4f0000000007070000070700147f7f14147f7f1400242e6b6b3a1200006333180c666300"
    "00327f4d4d777250000000040603010000001c3e63410000000041633e1c0000082a3e1c1c3e2a080008083e3e080800"
    "000080e0600000000008080808080800000000606000000000406030180c0602003e7f49457f3e000040447f7f404000"
    "00627351494f460000226349497f360000181814167f7f1000276745457d3900003e7f49497b3200000303797d070300"
    "00367f49497f360000266f49497f3e000000002424000000000080e46400000000081c36634141000014141414141400"
    "00414163361c080000020351590f0600003e7f414d4f2e00007c7e0b0b7e7c00007f7f49497f3600003e7f4141632200"
    "007f7f41633e1c00007f7f4949414100007f7f0909010100003e7f41497b3a00007f7f08087f7f000000417f7f410000"
    "002060417f3f0100007f7f1c36634100007f7f4040404000007f7f060c067f7f007f7f0e1c7f7f00003e7f41417f3e00"
    "007f7f09090f0600001e3f21617f5e00007f7f19396f460000266f49497b32000001017f7f010100003f7f40407f3f00"
    "001f3f60603f1f00007f7f3018307f7f0063771c1c77630000070f78780f0700006171594d47430000007f7f41410000"
    "0002060c18306040000041417f7f000000080c06060c0800c0c0c0c0c0c0c0c0000001030604000000207454547c7800"
    "007f7f44447c380000387c44446c280000387c44447f7f0000387c54545c580000087e7f090302000098bca4a4fc7c00"
    "007f7f04047c78000000007d7d0000000040c08080fd7d00007f7f30386c44000000417f7f400000007c7c1830187c7c"
    "007c7c04047c780000387c44447c380000fcfc24243c180000183c2424fcfc00007c7c04040c080000485c5454742000"
    "04043f7f44642000003c7c40407c3c00001c3c60603c1c00001c7c3018307c1c00446c38386c4400009cbca0a0fc7c00"
    "004464745c4c44000008083e77414100000000ffff000000004141773e0808000002030103020301aa55aa55aa55aa55"
)


RGB565 = 1


class FrameBuffer:
    """Subset of MicroPython's framebuf.FrameBuffer (RGB565 only)."""

    def __init__(self, buf, w, h, fmt, stride=None):
        self.buf = buf
        self.w = w
        self.h = h
        self.mv = memoryview(buf).cast("B")

    def _px(self, x, y, c):
        i = (y * self.w + x) * 2
        self.mv[i] = c & 0xFF
        self.mv[i + 1] = (c >> 8) & 0xFF

    def pixel(self, x, y, c=None):
        if not (0 <= x < self.w and 0 <= y < self.h):
            return None if c is None else None
        i = (y * self.w + x) * 2
        if c is None:
            return self.mv[i] | (self.mv[i + 1] << 8)
        self._px(x, y, c)

    def fill(self, c):
        self.mv[:] = bytes((c & 0xFF, (c >> 8) & 0xFF)) * (self.w * self.h)

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes((c & 0xFF, (c >> 8) & 0xFF)) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 2
            self.mv[i:i + len(row)] = row

    def hline(self, x, y, w, c):
        self.fill_rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill_rect(x, y, 1, h, c)

    def rect(self, x, y, w, h, c, f=False):
        if f:
            self.fill_rect(x, y, w, h, c)
            return
        self.fill_rect(x, y, w, 1, c)
        self.fill_rect(x, y + h - 1, w, 1, c)
        self.fill_rect(x, y, 1, h, c)
        self.fill_rect(x + w - 1, y, 1, h, c)

    def blit(self, src, x, y, key=-1, palette=None):
        sx0, sy0 = max(0, -x), max(0, -y)
        sx1, sy1 = min(src.w, self.w - x), min(src.h, self.h - y)
        if sx1 <= sx0 or sy1 <= sy0:
            return
        smv, dmv, sw, dw = src.mv, self.mv, src.w, self.w
        n = (sx1 - sx0) * 2
        if key == -1:
            for sy in range(sy0, sy1):
                si = (sy * sw + sx0) * 2
                di = ((sy + y) * dw + sx0 + x) * 2
                dmv[di:di + n] = smv[si:si + n]
            return
        klo, khi = key & 0xFF, (key >> 8) & 0xFF
        for sy in range(sy0, sy1):
            si = (sy * sw + sx0) * 2
            di = ((sy + y) * dw + sx0 + x) * 2
            for k in range(0, n, 2):
                a = smv[si + k]
                b = smv[si + k + 1]
                if a != klo or b != khi:
                    dmv[di + k] = a
                    dmv[di + k + 1] = b

    def text(self, s, x, y, c=1):
        for ch in s:
            o = ord(ch)
            if o < 32 or o > 127:
                o = 127
            base = (o - 32) * 8
            for j in range(8):
                col = FONT[base + j]
                xx = x + j
                if 0 <= xx < self.w:
                    yy = y
                    while col:
                        if col & 1 and 0 <= yy < self.h:
                            self._px(xx, yy, c)
                        col >>= 1
                        yy += 1
            x += 8


def install_framebuf():
    m = types.ModuleType("framebuf")
    m.FrameBuffer = FrameBuffer
    m.RGB565 = RGB565
    sys.modules["framebuf"] = m


class DesktopHAL:
    name = "desktop"

    def __init__(self, scale, mute):
        import pygame
        self.pg = pygame
        pygame.init()
        self.scale = scale
        self.screen = pygame.display.set_mode((128 * scale, 128 * scale))
        pygame.display.set_caption("Starpuff (Thumby Color port)")
        self.clock = pygame.time.Clock()
        self.buf = bytearray(128 * 128 * 2)
        self.fb = FrameBuffer(self.buf, 128, 128, RGB565)
        self.surface = pygame.Surface((128, 128), depth=16, masks=(0xF800, 0x07E0, 0x001F, 0))
        self.save_path = os.path.join(HERE, "..", ".desktop_save.dat")
        self.mute = mute
        self.audio_ok = False
        self.cur = [0, 0, 0]
        self.wavs = {}
        self.wav_next = 0
        if not mute:
            try:
                pygame.mixer.init(22050, -16, 1, 256)
                pygame.mixer.set_num_channels(8)
                self.audio_ok = True
                self.sounds = {}
                sfx_dir = os.path.join(GAME, "sfx")
                for name in os.listdir(sfx_dir):
                    if name.endswith(".wav"):
                        self.wavs[name[:-4]] = pygame.mixer.Sound(os.path.join(sfx_dir, name))
            except Exception:
                self.audio_ok = False
        k = pygame
        self.keymap = ((k.K_UP, 1), (k.K_DOWN, 2), (k.K_LEFT, 4), (k.K_RIGHT, 8),
                       (k.K_x, 16), (k.K_SPACE, 16), (k.K_z, 32),
                       (k.K_q, 64), (k.K_w, 128), (k.K_RETURN, 256), (k.K_ESCAPE, 256))

    def frame(self):
        pg = self.pg
        self.surface.get_buffer().write(bytes(self.buf))
        self.screen.blit(pg.transform.scale(self.surface, self.screen.get_size()), (0, 0))
        pg.display.flip()
        self.clock.tick(30)
        for e in pg.event.get():
            if e.type == pg.QUIT:
                raise SystemExit
        keys = pg.key.get_pressed()
        b = 0
        for key, bit in self.keymap:
            if keys[key]:
                b |= bit
        return self.fb, b

    def _sine(self, f):
        """Looping sine like the Thumby Color's ToneSoundResource."""
        f = int(f)
        if f not in self.sounds:
            import array
            import math
            rate = 22050
            cycles = max(1, round(f * 0.1))          # ~0.1 s, whole cycles
            n = int(round(rate * cycles / f))
            wave = array.array("h", [int(14000 * math.sin(2 * math.pi * cycles * i / n))
                                     for i in range(n)])
            self.sounds[f] = self.pg.mixer.Sound(buffer=wave.tobytes())
        return self.sounds[f]

    def sfx_ready(self):
        return bool(self.wavs)

    def sfx(self, name, vol):
        snd = self.wavs.get(name)
        if snd is None:
            return
        c = self.pg.mixer.Channel(3 + self.wav_next)
        self.wav_next ^= 1
        c.set_volume(min(1.0, vol))
        c.play(snd)

    def tone(self, ch, freq, vol):
        if not self.audio_ok:
            return
        f = int(freq) if freq > 0 and vol > 0 else 0
        if f == self.cur[ch]:
            return
        self.cur[ch] = f
        c = self.pg.mixer.Channel(ch)
        if f == 0:
            c.stop()
        else:
            c.set_volume(min(1.0, vol * 2))
            c.play(self._sine(f), loops=-1)

    def rumble(self, v):
        pass

    def load(self):
        try:
            with open(self.save_path, "rb") as f:
                return f.read()
        except OSError:
            return None

    def save(self, data):
        with open(self.save_path, "wb") as f:
            f.write(data)

    def shutdown(self):
        self.pg.quit()


def main():
    scale = 4
    mute = "--mute" in sys.argv
    if "--scale" in sys.argv:
        scale = int(sys.argv[sys.argv.index("--scale") + 1])
    install_framebuf()
    os.chdir(GAME)
    sys.path.insert(0, GAME)
    import game
    try:
        game.Game(DesktopHAL(scale, mute)).run()
    except SystemExit:
        pass


if __name__ == "__main__":
    main()
