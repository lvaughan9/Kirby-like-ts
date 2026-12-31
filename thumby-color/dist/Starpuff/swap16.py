# Fast RGB565 byte swap for the mainline rp2 backend (viper native code).
# Kept in its own module so that platforms without the viper emitter can
# fall back to the slow pure-Python version in hal_rp2.py.
import micropython


@micropython.viper
def swap16(src: ptr16, dst: ptr16, n: int):
    i = 0
    while i < n:
        v = src[i]
        dst[i] = ((v >> 8) | (v << 8)) & 0xFFFF
        i += 1
