# Starpuff: Thumby Color port

A MicroPython port of this repo's Kirby-like platformer for the
[TinyCircuits Thumby Color](https://thumby.us/) (RP2350, 128x128 colour screen).
It started from the lightweight TypeScript/Kaboom version in `../src` and
uses the original art in `../public`. It has been expanded into a complete
game:

- **6 worlds, 26 stages**:
  - **Main game:** Cotton Hills, Sunset Dunes, Starlit Spires and Frost Palace,
    each with 3 stages and a boss. World 1 opens with the two original levels,
    ported tile-for-tile. Each world recolours the original tileset and enemies.
  - **Post-game:** Beating Thunderhead plays the ending and opens two more
    worlds with new art and mechanics, each with 4 stages and a boss.
    - **Bubble Reef:** underwater stages where you swim with unlimited strokes,
      currents push you around and bubble columns lift you. New enemies are
      pufferfish that inflate into spiky balls and jellyfish that are too
      stingy to inhale.
    - **Clockwork Keep:** conveyor belts, springs, crumbling blocks, and red
      and blue switch blocks that swap when you bump or shoot a `!` block.
      New enemies are rolling sawblades and wind-up toys.
- **6 bosses**: Capt. Goggles, Flarebulb, Gale Owl, Thunderhead, King Pincher
  and Gearheart.
  - **King Pincher** guards with his claws raised, so stars just clink off.
    Hit him while a claw is out.
  - **Gearheart** flips the switch blocks every time he stomps.
  - Beating Gearheart plays the true ending.
- **The original moveset**: walk, jump, float (up to 10 jumps in the air),
  inhale enemies and spit them back out as stars. New hazards and enemies
  include spikes, hoppers, walkers and moving planks.
- **Collectables**: 3 star shards hidden in every stage (60 in total),
  berries that heal, and extra lives.
- **Menus and screens**: title screen, main menu (continue, new game,
  options, credits), world and stage select map, pause menu, stage clear,
  game over, two endings and credits.
- **Options**: music, sound effects and rumble on/off, plus erase save.
  Progress saves automatically.
- **Original chiptune music** for each world, the bosses, the map and the
  endings, in two voices: the melody plus an octave-lower harmony voice.
  Sound effects are pre-rendered WAVs with smooth pitch sweeps, pulse and
  triangle tones, and noise for impacts.

## Controls

| Button | Action |
|--------|--------|
| D-pad left/right | walk |
| A | jump; press again in the air to float; in water, swim upward |
| B (hold) | inhale an enemy in front of you |
| B (with a full mouth) | spit it out as a star |
| D-pad down (full mouth) | swallow it instead |
| MENU | pause |
| World map | left/right picks a stage, up/down (or LB/RB) changes world |

## Installing

### Official Thumby Color firmware (recommended)

The official firmware is MicroPython plus the TinyCircuits engine. Copy the
**compiled** game folder `dist/Starpuff/` into `/Games/` on the device, so
you end up with `/Games/Starpuff/main.py`. You can do this with the
[Thumby Color Code Editor](https://color.thumby.us/code/), or with
[`mpremote`](https://docs.micropython.org/en/latest/reference/mpremote.html):

```sh
mpremote cp -r thumby-color/dist/Starpuff :/Games/
```

`dist/Starpuff` has the game code precompiled to `.mpy` bytecode (46 KB,
down from 106 KB of source), so the device doesn't have to compile the
source at start-up. That compile step is the biggest temporary memory spike.
The plain `Starpuff/` source folder also works if you copy it instead; it
just starts slower and needs more memory. Don't mix the two in one folder:
MicroPython loads a `.py` file in preference to the `.mpy` next to it.

Then start **Starpuff** from the launcher. `hal_engine.py` is the bridge to
the official engine:

- **Graphics:** draws through `engine_draw.back_fb()`.
- **Buttons:** reads them through `engine_io`.
- **Music:** two tone channels (0 and 1).
- **Sound effects:** WAV files from `sfx/`, on channels 2 and 3.
- **Rumble:** `engine_io.rumble`.
- **Saves:** `engine_save`.

**About the sound.** The engine's tone generator is a sine wave that fades
out and back in for about 9 ms whenever its pitch changes. Effects made from
fast pitch sweeps therefore come out choppy, so they are pre-rendered as
8-bit 11 kHz WAVs instead. The 25 effects total 89 KB and load once at
start-up into the engine's flash scratch area, which uses no game RAM. The
speaker is driven by a 512-level PWM, so the mix is set to use most of that
range. The music then gets about 320 levels instead of 90, which sounds
cleaner, and it ducks while an effect plays so the sum never clips.

Mainline MicroPython has a single square-wave PWM pin, so it plays the
melody and tone versions of the effects instead.

### Mainline MicroPython (github.com/micropython/micropython)

The game also runs on upstream MicroPython's `rp2` port, with no
TinyCircuits engine. In that case `hal_rp2.py` drives the hardware directly:
the GC9107 display over SPI0 (both panel revisions the official firmware
detects), the buttons, the PWM speaker and the rumble motor. Pins and
display init sequences match the official engine's drivers.

1. Build the RP2350 firmware (or download `RPI_PICO2` from micropython.org):
   ```sh
   cd micropython && make -C mpy-cross
   make -C ports/rp2 BOARD=RPI_PICO2 submodules
   make -C ports/rp2 BOARD=RPI_PICO2
   ```
2. Put the Thumby Color in BOOTSEL mode: switch it off, hold the D-pad down
   and switch it on. Copy `ports/rp2/build-RPI_PICO2/firmware.uf2` to the
   drive that appears. This replaces the official firmware; you can reflash
   TinyCircuits' firmware the same way afterwards.
3. Copy the game and the boot file:
   ```sh
   mpremote cp -r thumby-color/dist/Starpuff :/Starpuff
   mpremote cp thumby-color/mainline_main.py :main.py
   mpremote reset
   ```

## Project layout

```
thumby-color/
  dist/Starpuff/       compiled game folder to install (generated by build_dist.py)
  Starpuff/            game source (also runs as-is)
    main.py            entry point
    hal*.py            hardware backends (engine / mainline rp2 / desktop test)
    game.py            scenes: title, menus, world map, gameplay, ending
    actors.py          player, enemies, items, platforms
    bosses.py          the six bosses
    level.py           level loading, drawing, tile collision
    audio.py           tone sequencer, music and sound effects
    save.py            progress and settings
    assets/            generated sprite sheets and levels (RGB565)
    sfx/               generated sound effects (8-bit WAV)
  tools/
    build_assets.py    regenerates Starpuff/assets from ../public + levels/
    levels/            stage sources (see levels/README.md)
    art.py             extra pixel art (spikes, HUD icons, crowns, ...)
    art_w5.py, art_w6.py  art for Bubble Reef and Clockwork Keep
    mp_run.py          headless test scenarios for the MicroPython unix port
    play_desktop.py    play on a computer (CPython + pygame)
    build_dist.py      compiles Starpuff/ into dist/Starpuff/ with mpy-cross
    build_audio.py     renders Starpuff/sfx/*.wav (+ listening previews)
  mainline_main.py     /main.py for mainline MicroPython
```

## Rebuilding the compiled game

After changing anything in `Starpuff/`, regenerate `dist/Starpuff/`:

```sh
pip install mpy-cross            # or build it: make -C micropython/mpy-cross
python3 thumby-color/tools/build_dist.py     # --mpy-cross PATH to pick one
```

It needs an `mpy-cross` that writes `.mpy` version 6 (MicroPython 1.22 or
newer). The Thumby Color firmware is MicroPython 1.24, which reads version
6.3 files. `main.py` stays as source because the launcher runs it as a
script. `swap16.py` (fast native code for the mainline backend) also stays
as source, so it's compiled on the device for that device's CPU.

## Rebuilding the sound effects

```sh
python3 thumby-color/tools/build_audio.py
```

This renders `Starpuff/sfx/*.wav` from the effect timelines in
`Starpuff/audio.py`. It also writes listening previews to
`tools/preview/audio/`:

- 16-bit copies of every effect.
- `_before` versions of a few effects, as the old tone engine played them.
- `music_NN_before.wav` / `music_NN_after.wav` for every song. These imitate
  the device's output (the sine fades and the 9-bit PWM) with the old and
  new music settings.

Rebuild `dist/` afterwards.

## Rebuilding assets

`build_assets.py` needs Python 3 and Pillow:

```sh
python3 thumby-color/tools/build_assets.py            # everything
python3 thumby-color/tools/build_assets.py --world 5   # just one world's stages
```

Each map cell is pre-composited (background, clouds and platforms merged and
recoloured) into one 16x16 tile. Drawing a frame is therefore about 80
opaque `framebuf.blit` calls, and each stage loads in roughly 20-30 KB of RAM.

## Playing on a computer

```sh
pip install pygame          # or pygame-ce
python3 thumby-color/tools/play_desktop.py      # --scale 6, --mute
```

Arrow keys are the D-pad, **X**/Space is A, **Z** is B, Enter/Esc is MENU,
and Q/W are LB/RB. The runner uses the same game code with a small
pure-Python stand-in for MicroPython's `framebuf`.

## Testing on a computer

`tools/mp_run.py` runs the real game code on the MicroPython unix port, with
scripted input and PPM screenshots:

```sh
micropython tools/mp_run.py menus /tmp     # walk through every menu
micropython tools/mp_run.py fuzz /tmp      # random play on all 26 stages
MPDEBUG=INVULN micropython tools/mp_run.py boss3 /tmp 8000   # auto-play a boss
```

## Credits

The original game, art and level design are by JSLegend (MIT,
see `../LICENSE`). The port, new stages, bosses, extra pixel art and music
were made for this port.
