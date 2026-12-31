# Starpuff - a Thumby Color (MicroPython) port of JSLegend's "Kirby-like-ts".
#
# Thumby Color launcher: copy this folder to /Games/Starpuff and pick it from
# the games list.  Mainline MicroPython: see thumby-color/README.md.
import os
import sys


def _game_dir():
    def has_assets(d):
        try:
            return "assets" in os.listdir(d if d else ".")
        except OSError:
            return False

    if has_assets(""):
        return ""            # launcher already chdir'd into the game folder
    try:
        d = __file__.rsplit("/", 1)[0] if "/" in __file__ else ""
        if d and has_assets(d):
            return d
    except NameError:
        pass
    for d in ("/Games/Starpuff", "/Starpuff"):
        if has_assets(d):
            return d
    return ""


_d = _game_dir()
if _d:
    os.chdir(_d)
    if _d not in sys.path:
        sys.path.insert(0, _d)

from hal import get_hal  # noqa: E402
from game import Game  # noqa: E402

Game(get_hal()).run()
