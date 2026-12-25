# Method

## Approach

1. **Static reading.** `tools/z80dis.py` disassembles the snapshot. Nearly all the game logic lies between `$7C43` and `$C0FF`.
2. **Running it.** `tools/trace.c` is a small headless Spectrum emulator. It scripts the keyboard and joystick, and records executed instructions, memory writes and timings.
3. **Testing the reading.** Where possible, a claim was checked by experiment:
   - The level decoder was rewritten in Python and compared with the memory of the running game on 73 levels.
   - The beam checks were patched out to see whether flicker increased.
   - Random players were run for 24 games to confirm that chain pops and bubble landings go through the logic map.

## Repeating it

You need Python 3, a C compiler and your own 48K snapshot in version 1 `.z80` format, saved in the top folder of this project as `bubblebobble.z80`. The findings are for the file with SHA-1 `908de5e13547de009c9a1f2821911149f48dbb62`, saved on the title screen.

```bash
cd bubble-bobble/tools
cc -O2 -Wno-parentheses -Wno-dangling-else -o trace trace.c
mkdir -p work

python3 z80dis.py ../../bubblebobble.z80 A3AD A7C0      # disassemble a range
python3 analyze.py ../../bubblebobble.z80               # decode levels and currents
python3 export.py ../../bubblebobble.z80 ./trace work   # rebuild js/data.js
python3 tearing.py ./trace work/mem.bin work/regs.txt work   # beam experiment
```

`export.py` also writes the `mem.bin` and `regs.txt` files that `trace` and `tearing.py` need.

## Memory map

| Address | Contents |
|---|---|
| `$4000` | Screen, 6,912 bytes |
| `$5B80` | Sprites for the first enemy, facing right |
| `$5CE0` | Pop effects, 14 slots |
| `$61A8` | Level layouts |
| `$7491` | Enemies and settings, 16 bytes per level |
| `$79AF` | Air currents |
| `$8D0C` | Main loop |
| `$8D72` | Interrupt handler |
| `$9603` | Generated copy routine, later the item table |
| `$A3AD` | Sprite loop with beam checks |
| `$AA60` | Player and enemy movement |
| `$B62C` | Bubble movement and drawing |
| `$E000` | Clean copy of the background |
| `$F800` | Logic map |
| `$FC00` | Interrupt vector block, sharing its last byte with the next table |
| `$FD00` | Screen row addresses |
| `$FD80` | Sprite records, 10 bytes each |
| `$FED8` | Bubble records, 12 of 10 bytes |

## What to be careful about

- **Timing.** The emulator counts processor cycles exactly but only approximates the slowdown when the display and processor compete for memory. Treat scan line figures as good to within a few percent.
- **One copy.** Everything comes from a single snapshot, which may differ from the original tape.
- **Intent.** The code shows what the program does. Why it was done is our interpretation, and the pages say so where it matters.
- **Triggered by hand.** Water and fire were started by writing to the game's event slot (`$FFF7` to `$FFFA`). No enemy touched the fire during those runs, so its effect on enemies comes from the code alone.
- **128K sound.** The program contains code for the 128K machine's sound chip. It is disabled in this snapshot and was not studied.
