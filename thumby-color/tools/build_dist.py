#!/usr/bin/env python3
"""Build the ready-to-install game folder with precompiled MicroPython.

    python3 thumby-color/tools/build_dist.py [--mpy-cross PATH]
    python3 thumby-color/tools/build_dist.py --check   # is dist/ up to date?

Writes thumby-color/dist/Starpuff/, which is what goes on the device
(/Games/Starpuff on the Thumby Color).  Every game module is compiled to
.mpy bytecode with mpy-cross, so the device doesn't have to compile ~100 KB
of Python source at start-up (the biggest temporary memory spike).

What stays as source, and why:
  main.py    the launcher runs it with execfile(), which needs source
  swap16.py  viper native code for the mainline-MicroPython backend; it is
             compiled on the device so it matches that build's CPU

Not included: hal_host.py (desktop tests only).

mpy-cross: pass --mpy-cross, set MPY_CROSS, or have `mpy-cross` on PATH
(pip install mpy-cross, or build it from the micropython repo:
`make -C mpy-cross`).  It must emit .mpy version 6 (MicroPython 1.22+); the
Thumby Color firmware is MicroPython 1.24 (version 6.3).  Bytecode-only .mpy
files of version 6 load on any MicroPython with that major version.
"""
import os
import shutil
import subprocess
import sys

import filecmp
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, "..", "Starpuff"))
DIST = os.path.abspath(os.path.join(HERE, "..", "dist", "Starpuff"))
OUT = DIST

KEEP_SOURCE = ("main.py", "swap16.py")
SKIP = ("hal_host.py",)


def find_mpy_cross():
    if "--mpy-cross" in sys.argv:
        return sys.argv[sys.argv.index("--mpy-cross") + 1]
    if os.environ.get("MPY_CROSS"):
        return os.environ["MPY_CROSS"]
    found = shutil.which("mpy-cross")
    if found:
        return found
    sys.exit("mpy-cross not found: pass --mpy-cross PATH, set MPY_CROSS, "
             "or `pip install mpy-cross`")


def same_tree(a, b):
    c = filecmp.dircmp(a, b)
    if c.left_only or c.right_only or c.diff_files or c.funny_files:
        return False
    # dircmp compares shallowly (size + mtime); confirm contents
    for name in c.common_files:
        if not filecmp.cmp(os.path.join(a, name), os.path.join(b, name), shallow=False):
            return False
    return all(same_tree(os.path.join(a, d), os.path.join(b, d)) for d in c.common_dirs)


def main():
    global OUT
    check = "--check" in sys.argv
    if check:
        OUT = os.path.join(tempfile.mkdtemp(), "Starpuff")
    mpy_cross = find_mpy_cross()
    ver = subprocess.run([mpy_cross, "--version"], capture_output=True, text=True).stdout.strip()
    if "mpy v6" not in ver:
        sys.exit("need an mpy-cross that emits .mpy v6 (MicroPython 1.22+), got: " + ver)
    print("using", ver)

    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "assets"))

    src_bytes = 0
    out_bytes = 0
    for name in sorted(os.listdir(SRC)):
        path = os.path.join(SRC, name)
        if not name.endswith(".py") or name in SKIP:
            continue
        src_bytes += os.path.getsize(path)
        if name in KEEP_SOURCE:
            shutil.copy2(path, os.path.join(OUT, name))
            out_bytes += os.path.getsize(path)
            print("  %-16s kept as source" % name)
            continue
        dst = os.path.join(OUT, name[:-3] + ".mpy")
        # -s keeps the plain file name in tracebacks (last_crash.txt)
        r = subprocess.run([mpy_cross, "-s", name, "-o", dst, path], capture_output=True, text=True)
        if r.returncode:
            sys.exit("mpy-cross failed on %s:\n%s" % (name, r.stderr or r.stdout))
        out_bytes += os.path.getsize(dst)
        print("  %-16s -> %s (%d bytes)" % (name, os.path.basename(dst), os.path.getsize(dst)))

    shutil.copy2(os.path.join(SRC, "icon.bmp"), OUT)
    assets = 0
    for name in sorted(os.listdir(os.path.join(SRC, "assets"))):
        if name.endswith(".bin"):
            shutil.copy2(os.path.join(SRC, "assets", name), os.path.join(OUT, "assets", name))
            assets += os.path.getsize(os.path.join(SRC, "assets", name))

    os.makedirs(os.path.join(OUT, "sfx"))
    for name in sorted(os.listdir(os.path.join(SRC, "sfx"))):
        if name.endswith(".wav"):
            shutil.copy2(os.path.join(SRC, "sfx", name), os.path.join(OUT, "sfx", name))
            assets += os.path.getsize(os.path.join(SRC, "sfx", name))

    print("code: %d KB of source -> %d KB on the device" % (src_bytes // 1024, out_bytes // 1024))
    print("assets + sound: %d KB; total %d KB" % (assets // 1024, (assets + out_bytes) // 1024 + 3))
    if check:
        ok = os.path.isdir(DIST) and same_tree(OUT, DIST)
        shutil.rmtree(os.path.dirname(OUT))
        print("dist/Starpuff is up to date" if ok else
              "dist/Starpuff is STALE: run tools/build_dist.py")
        sys.exit(0 if ok else 1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
