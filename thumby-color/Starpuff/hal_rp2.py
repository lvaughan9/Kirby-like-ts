# Backend for mainline MicroPython (github.com/micropython/micropython, rp2 port,
# RPI_PICO2 build) running on the Thumby Color hardware without the TinyCircuits
# engine.  Pin assignments and the display init sequences mirror the official
# engine's drivers (engine_io_rp3.h / engine_display_driver_rp2_gc9107.c).
import framebuf
import time
from machine import Pin, SPI, PWM

from hal import UP, DOWN, LEFT, RIGHT, A, B, LB, RB, MENU, FPS

# Display (SPI0)
PIN_SCK = 18
PIN_MOSI = 19
PIN_CS = 17
PIN_DC = 16
PIN_RST = 4
PIN_BL = 7
# Buttons (active low, pull-ups)
BUTTON_PINS = ((1, UP), (3, DOWN), (0, LEFT), (2, RIGHT), (21, A), (25, B),
               (6, LB), (22, RB), (26, MENU))
PIN_AUDIO = 23
PIN_AUDIO_EN = 20
PIN_RUMBLE = 5

try:
    from swap16 import swap16  # viper: fast RGB565 byte swap
except Exception:
    def swap16(src, dst, n):
        for i in range(0, n * 2, 2):
            dst[i] = src[i + 1]
            dst[i + 1] = src[i]


class HAL:
    name = "mainline-rp2"

    def __init__(self):
        self.buf = bytearray(128 * 128 * 2)
        self.fb = framebuf.FrameBuffer(self.buf, 128, 128, framebuf.RGB565)
        self.tx = bytearray(128 * 128 * 2)
        self._btns = [(Pin(p, Pin.IN, Pin.PULL_UP), bit) for p, bit in BUTTON_PINS]
        self._init_display()
        self._audio_en = Pin(PIN_AUDIO_EN, Pin.OUT, value=1)
        self._pwm = PWM(Pin(PIN_AUDIO))
        self._pwm.duty_u16(0)
        self._freq = 0
        self._tone_state = [(0, 0), (0, 0), (0, 0)]
        self._rumble = PWM(Pin(PIN_RUMBLE))
        self._rumble.freq(20000)
        self._rumble.duty_u16(0)
        self._period = 1000000 // FPS
        self._next = time.ticks_us()

    # ---------------------------------------------------------------- display
    def _cmd(self, c, data=None):
        self.cs(0)
        self.dc(0)
        self.spi.write(bytes((c,)))
        self.dc(1)
        if data:
            self.spi.write(bytes(data))
        self.cs(1)

    def _bitbang_read_id(self, cmd):
        sck = Pin(PIN_SCK, Pin.OUT, value=0)
        sda = Pin(PIN_MOSI, Pin.OUT)
        self.cs(0)
        self.dc(0)
        for i in range(7, -1, -1):
            sck(0)
            sda((cmd >> i) & 1)
            sck(1)
        self.dc(1)
        sda = Pin(PIN_MOSI, Pin.IN)
        v = 0
        for i in range(7, -1, -1):
            sck(0)
            time.sleep_ms(1)
            sck(1)
            if sda():
                v |= 1 << i
        self.cs(1)
        time.sleep_ms(20)
        return v

    def _init_display(self):
        self.cs = Pin(PIN_CS, Pin.OUT, value=1)
        self.dc = Pin(PIN_DC, Pin.OUT, value=0)
        self.rst = Pin(PIN_RST, Pin.OUT, value=1)
        self.bl = Pin(PIN_BL, Pin.OUT, value=0)
        Pin(PIN_SCK, Pin.OUT, value=0)
        self.rst(1)
        time.sleep_ms(50)
        self.rst(0)
        time.sleep_ms(50)
        self.rst(1)
        time.sleep_ms(150)
        id2 = self._bitbang_read_id(0xDB)
        id3 = self._bitbang_read_id(0xDC)
        self.gc9107 = (id2 == 0x91 and id3 == 0x07)
        # miso=None: SPI0's default MISO is GPIO16, which is the display DC line
        self.spi = SPI(0, baudrate=62_500_000, polarity=1, phase=1, bits=8,
                       sck=Pin(PIN_SCK), mosi=Pin(PIN_MOSI), miso=None)
        self.dc = Pin(PIN_DC, Pin.OUT, value=1)
        c = self._cmd
        if self.gc9107:
            self.cs(1)
            time.sleep_ms(5)
            self.rst(0)
            time.sleep_ms(50)
            self.rst(1)
            time.sleep_ms(120)
            c(0xFE)
            c(0xEF)
            c(0xB0, (0xC0,))
            c(0xB1, (0x80,))
            c(0xB2, (0x2F,))
            c(0xB3, (0x03,))
            c(0xB7, (0x01,))
            c(0xB6, (0x19,))
            c(0xAC, (0xC8,))
            c(0xAB, (0x0F,))
            c(0x3A, (0x05,))
            c(0xB4, (0x04,))
            c(0xA8, (0x07,))
            c(0xB8, (0x08,))
            c(0xE7, (0x5A,))
            c(0xE8, (0x23,))
            c(0xE9, (0x47,))
            c(0xEA, (0x99,))
            c(0xC6, (0x30,))
            c(0xC7, (0x1F,))
            c(0xF0, (0x05, 0x1D, 0x51, 0x2F, 0x85, 0x2A, 0x11, 0x62, 0x00, 0x07, 0x07, 0x0F, 0x08, 0x1F))
            c(0xF1, (0x2E, 0x41, 0x62, 0x56, 0xA5, 0x3A, 0x3F, 0x60, 0x0F, 0x07, 0x0A, 0x18, 0x18, 0x1D))
            c(0x11)
            time.sleep_ms(120)
            c(0x29)
            time.sleep_ms(10)
            x0, y0, madctl = 0, 0, 0x00
        else:
            self.cs(1)
            self.rst(1)
            time.sleep_ms(50)
            self.rst(0)
            time.sleep_ms(50)
            self.rst(1)
            time.sleep_ms(150)
            c(0x11)
            time.sleep_ms(120)
            c(0xB1, (0x05, 0x3C, 0x3C))
            c(0xB2, (0x05, 0x3C, 0x3C))
            c(0xB3, (0x05, 0x3C, 0x3C, 0x05, 0x3C, 0x3C))
            c(0xB4, (0x03,))
            c(0xC0, (0xA4, 0x04, 0x84))
            c(0xC1, (0xC8,))
            c(0xC2, (0x0D, 0x00))
            c(0xC3, (0x8D, 0x2A))
            c(0xC4, (0x8D, 0xEE))
            c(0xC5, (0x1D,))
            c(0xE0, (0x0C, 0x0A, 0x06, 0x00, 0x1A, 0x11, 0x0B, 0x0A, 0x0B, 0x0C, 0x19, 0x33, 0x00, 0x06, 0x02, 0x10))
            c(0xE1, (0x0D, 0x0F, 0x03, 0x00, 0x11, 0x0A, 0x06, 0x08, 0x09, 0x0D, 0x1C, 0x3A, 0x00, 0x09, 0x07, 0x10))
            c(0x35, (0x00,))
            c(0x3A, (0x05,))
            c(0x21)
            c(0x29)
            x0, y0, madctl = 2, 3, 0xC8
        c(0x36, (madctl,))
        c(0x2A, (0, x0, 0, x0 + 127))
        c(0x2B, (0, y0, 0, y0 + 127))
        self.fb.fill(0)
        self._present()
        self.bl(1)

    def _present(self):
        # framebuf stores little-endian RGB565, the panel wants big-endian
        swap16(self.buf, self.tx, 128 * 128)
        self._cmd(0x2C)
        self.cs(0)
        self.dc(1)
        self.spi.write(self.tx)
        self.cs(1)

    # ---------------------------------------------------------------- frame
    def frame(self):
        self._present()
        now = time.ticks_us()
        wait = time.ticks_diff(self._next, now)
        if wait > 0:
            time.sleep_us(wait)
            self._next = time.ticks_add(self._next, self._period)
        else:
            self._next = time.ticks_add(now, self._period)
        b = 0
        for pin, bit in self._btns:
            if not pin():
                b |= bit
        return self.fb, b

    # ---------------------------------------------------------------- audio
    def tone(self, ch, freq, vol):
        # one PWM pin: sound effects (2) take priority over the melody (0);
        # the harmony voice (1) is dropped
        self._tone_state[ch] = (freq, vol)
        f, v = self._tone_state[2]
        if f <= 0 or v <= 0:
            f, v = self._tone_state[0]
        if f <= 0 or v <= 0:
            if self._freq:
                self._pwm.duty_u16(0)
                self._freq = 0
            return
        f = int(f)
        if f < 20:
            f = 20
        if f != self._freq:
            self._pwm.freq(f)
            self._freq = f
        self._pwm.duty_u16(int(32768 * min(1.0, v)))

    def rumble(self, v):
        self._rumble.duty_u16(int(65535 * max(0.0, min(1.0, v))))

    # ---------------------------------------------------------------- save
    def load(self):
        try:
            with open("progress.dat", "rb") as f:
                return f.read()
        except OSError:
            return None

    def save(self, data):
        try:
            with open("progress.dat", "wb") as f:
                f.write(data)
        except OSError:
            pass

    def shutdown(self):
        self._pwm.duty_u16(0)
        self._rumble.duty_u16(0)
