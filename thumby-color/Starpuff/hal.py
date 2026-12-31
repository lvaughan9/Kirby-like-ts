# Hardware abstraction: picks the right backend for where we are running.
#
#   hal_engine  - Thumby Color official firmware (MicroPython + TinyCircuits engine)
#   hal_rp2     - mainline MicroPython (github.com/micropython/micropython) on the
#                 Thumby Color's RP2350, driving the screen/buttons/speaker directly
#   hal_host    - desktop MicroPython/CPython, headless (tests, screenshots)
#
# Every backend provides the same small interface:
#   frame()            -> (framebuf, buttons)  waits for the next 30 FPS tick
#   tone(ch, f, vol)   square/sine tone on channel 0 (music) or 1 (sfx); f=0 silences
#   rumble(v)          0.0 .. 1.0
#   load() / save(b)   persistent progress bytes
#   name               backend name

UP = 1
DOWN = 2
LEFT = 4
RIGHT = 8
A = 16
B = 32
LB = 64
RB = 128
MENU = 256

FPS = 30


def get_hal():
    try:
        import engine_main  # noqa: F401  (Thumby Color firmware)
        import hal_engine
        return hal_engine.HAL()
    except ImportError:
        pass
    import sys
    if sys.platform == "rp2":
        import hal_rp2
        return hal_rp2.HAL()
    import hal_host
    return hal_host.HAL()
