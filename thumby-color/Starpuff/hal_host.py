# Headless backend for running the game on a desktop MicroPython (unix port)
# for automated tests.  Input comes from a script callback, frames can be
# dumped as PPM screenshots.  Not used on the device.
import framebuf


class HAL:
    name = "host"

    def __init__(self):
        self.buf = bytearray(128 * 128 * 2)
        self.fb = framebuf.FrameBuffer(self.buf, 128, 128, framebuf.RGB565)
        self.frame_no = 0
        self.input = None        # callable(frame_no) -> buttons, set by tests
        self.on_frame = None     # callable(hal) called before each frame
        self.max_frames = 0      # 0 = unlimited
        self.tones = [(0, 0), (0, 0), (0, 0)]
        self.store = None
        self.rumbled = 0

    def frame(self):
        if self.on_frame:
            self.on_frame(self)
        self.frame_no += 1
        if self.max_frames and self.frame_no > self.max_frames:
            raise SystemExit
        b = self.input(self.frame_no) if self.input else 0
        return self.fb, b

    def tone(self, ch, freq, vol):
        self.tones[ch] = (freq, vol)

    def rumble(self, v):
        if v > 0:
            self.rumbled += 1

    def load(self):
        return self.store

    def save(self, data):
        self.store = bytes(data)

    def shutdown(self):
        pass

    def screenshot(self, path):
        out = bytearray()
        b = self.buf
        for i in range(0, len(b), 2):
            v = b[i] | (b[i + 1] << 8)
            out.append(((v >> 11) & 31) << 3)
            out.append(((v >> 5) & 63) << 2)
            out.append((v & 31) << 3)
        with open(path, "wb") as f:
            f.write(b"P6 128 128 255\n")
            f.write(out)
