# Digital archaeology: Ghosts 'n Goblins on the ZX Spectrum

How do you build a scrolling arcade game in 48K, on a 3.5 MHz processor with no graphics hardware? This project digs through the 1986 Spectrum version of Ghosts 'n Goblins to find out.

![The game painting one frame. Blue is the old picture, the yellow line is the TV beam.](img/painting.gif)

*One real frame being painted. Blue is the old picture, and the yellow line is the TV beam. The game starts just behind the beam and finishes before it catches up.*

**The interactive version** is `index.html` in this folder, with animations you can play, step through and break. GitHub shows HTML files as source, so see [the main README](../README.md) for how to view it.

## The top list

| | Technique | In short |
|---|---|---|
| 1 | **[Racing the TV beam with a stopwatch](beam.html)** | The screen is repainted in full view, with no hidden buffer. Each routine reports its estimated cost, and the game waits out the difference so painting starts at the right moment. Without the wait, the TV shows 100 times more half-drawn graphics. |
| 2 | **[The renderer writes the physics](collision.html)** | There is no collision map. While painting, the renderer notes where the ground and tombstones are, and the physics reads those notes. |
| 3 | **[The map is a program](map.html)** | The world is 931 four-byte instructions, 3,988 bytes in total. One byte of each is the address of the code to run. |
| 4 | **[Position is the animation](walk.html)** | Arthur's walk frame always matches his position within a screen byte, so 12 of 16 pre-shifted images never need to exist. |
| 5 | **[One ring does four jobs](lists.html)** | A single circular list is memory allocator, free list, drawing order and update order. Sorting averages 0.31 steps per loop. |
| 6 | **[The stack as a graphics chip](stack.html)** | Sprites are read with `POP`, backgrounds written with `PUSH`, and sprite data is stored in a zigzag to match the drawing path. |
| 7 | **[Aimed shots by drawing a line](tricks.html#aim)** | Enemies fire at any angle without multiplying or dividing. |
| 8 | **[Colour only at the edges](stack.html)** | A typical loop writes over 5,000 bytes of graphics but only a couple of colour bytes. Black-on-black columns hide sprites at the sides. |
| 9 | **[Code that rewrites itself](tricks.html#smc)** | Hot variables are stored inside the instructions that use them. |
| 10 | **[Something from nothing](tricks.html#rng)** | A random generator built on an addition, a bold font made from the ROM's, and water that ripples by rotating one tile. |

## How it was verified

Every claim on the list comes from reading the machine code. The central ones were then tested by running the game in a purpose-built emulator with measuring probes. [Field notes](notes.html) has the method, a memory map, the known limits and one open question.

## Tools

No dependencies beyond Python 3 and a C compiler. The game is not included, because it is copyrighted. You need your own 48K `.z80` snapshot (version 1 format). Addresses match the copy studied here. Save it in the top folder of this project, and run the commands below from `ghosts-n-goblins/`.

| File | Purpose |
|---|---|
| `tools/z80load.py` | Unpack a snapshot to a 64K memory image |
| `tools/z80dis.py` | Disassemble a range |
| `tools/codemap.py` | Follow the code from given entry points, with callers |
| `tools/mapdump.py` | Decode the level maps |
| `tools/z80emu.c` | Emulator with profiling, write logs and beam-tearing statistics |
| `tools/png.py` | Render a Spectrum screen to PNG |

```bash
python3 tools/z80load.py ../GhostsGoblins.z80 mem.bin
python3 tools/mapdump.py mem.bin -v
cc -O2 -w -o z80emu tools/z80emu.c
./z80emu mem.bin mem.bin.json out_ 3000 beam stats snap=100
```

## Credits

Game by Keith Burkhill, published by Elite in 1986, from Capcom's arcade original. Screenshots and short data excerpts are shown for commentary. The graphics routines were first documented at [emix8.org](https://www.emix8.org/ggdisasm/), the starting point for this work.
