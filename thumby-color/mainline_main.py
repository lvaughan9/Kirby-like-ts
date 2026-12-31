# Root main.py for *mainline* MicroPython on the Thumby Color.
# Copy the Starpuff folder to /Starpuff on the device and this file to /main.py.
import os
import sys

os.chdir("/Starpuff")
sys.path.insert(0, "/Starpuff")
exec(open("/Starpuff/main.py").read())
