# Shared tools

A small Spectrum emulator that Python scripts can drive. Used for every game except the first two. Ghosts 'n Goblins and Bubble Bobble have their own, older tools in their folders.

It needs Python 3 and a C compiler (`cc`). It builds itself on first use. Bring your own `.z80` snapshots, since the games are not included.

| File | What it does |
|---|---|
| `snap.py` | Reads `.z80` snapshots, 48K and 128K |
| `spec.c`, `spec.py` | The emulator. `Spec('game.z80')` gives you a machine: press keys with `at`, run with `frames`, call your own function at an address with `on`, log memory writes with `watch`, and disassemble with `dis` |
| `sheet.py` | Saves many screens in one picture |
| `z80dis.py`, `png.py` | Disassembler and image writer |

```python
from spec import Spec
s = Spec('game.z80')
s.at(60, 'enter')        # press Enter at frame 60
s.frames(300)            # run for six seconds
s.png('out_screen.png')
print(s.top(10, 256))    # where the time went
```

There is no Spectrum ROM inside. Calls to it are counted and skipped, apart from a stand-in for the routine that finds a pixel's address. If you have your own copy of the 48K ROM, use `Spec('game.z80', rom='48.rom')`, and the real one runs. Slowdown from shared video memory is off by default. An unconnected port always reads 255. Cobra needs more than that, so its scripts add it.

## Scripts for each game

Run them from the project folder, with your snapshot as the first argument. Where the list says `ROM`, give your copy of the 48K ROM as the second one.

On 31 December 2026 I corrected how the emulator counts the refresh register, which many games use as dice. Every comparison with a game still holds. Averages from random play can differ a little from the numbers on older pages.

| Script | Result |
|---|---|
| `head-over-heels/tools/rooms.py SNAPSHOT` | Decodes all 301 rooms |
| `head-over-heels/tools/play.py SNAPSHOT out_hoh.png` | Walks around and saves pictures |
| `fairlight-2/tools/trace.py SNAPSHOT` | Lists the commands that draw the first room |
| `fairlight-2/tools/rooms.py SNAPSHOT out_rooms.png` | Draws every room |
| `flying-shark/tools/timing.py SNAPSHOT` | The tearing experiment |
| `flying-shark/tools/strips.py SNAPSHOT` | Unpacks the landscape |
| `cobra/tools/landscape.py SNAPSHOT` | Rebuilds the picture from the maps and compares it with the game |
| `cobra/tools/timing.py SNAPSHOT` | Tearing with and without listening for the beam |
| `commando/tools/route.py SNAPSHOT` | Decodes the route and checks the erasers |
| `commando/tools/repair.py SNAPSHOT` | Plays with and without the self-repair |
| `green-beret/tools/scenery.py SNAPSHOT` | Decodes all four stages and compares them with the game |
| `green-beret/tools/timing.py SNAPSHOT` | Counts sprites caught by the beam |
| `mikie/tools/rooms.py SNAPSHOT` | Runs the room scripts and compares the result |
| `mikie/tools/walking.py SNAPSHOT` | Compares rebuilt walking and chase rules with the game |
| `starquake/tools/rooms.py SNAPSHOT` | Decodes all 512 rooms and compares them with the game |
| `starquake/tools/timing.py SNAPSHOT` | Measures the sprite drawing |
| `starstrike-2/tools/shapes.py SNAPSHOT` | Lists the 3D objects |
| `starstrike-2/tools/tearing.py SNAPSHOT` | Tearing with and without the pause |
| `terra-cresta/tools/map.py SNAPSHOT` | Decodes the map and compares a full lap with the game |
| `terra-cresta/tools/timing.py SNAPSHOT` | Tearing with and without the pause |
| `uridium/tools/dreadnoughts.py SNAPSHOT` | Decodes all 15 ships and rebuilds the shifted tiles, compared with the game |
| `uridium/tools/timing.py SNAPSHOT` | Tearing with and without the wait |
| `space-harrier/tools/verify.py SNAPSHOT` | Compares rebuilt floor, shrinking and dragon rules with the game, and tests the guard |
| `space-harrier/tools/script.py SNAPSHOT` | Decodes the script of all 15 stages |
| `batman/tools/rooms.py SNAPSHOT` | Decodes all 151 rooms and compares them with the game |
| `batman/tools/rules.py SNAPSHOT` | Measures jumps, second chances and the pills that trade places |
| `zynaps/tools/stages.py SNAPSHOT` | Decodes the landscapes and compares them with the game |
| `zynaps/tools/timing.py SNAPSHOT` | Tearing with and without the speed limit |
| `nebulus/tools/tower.py SNAPSHOT` | Decodes all eight towers |
| `nebulus/tools/beam.py SNAPSHOT` | Damaged pictures with and without the pause |
| `enduro-racer/tools/verify.py SNAPSHOT` | Rebuilds hills, road and course and compares them with the game |
| `enduro-racer/tools/timing.py SNAPSHOT` | Where the time goes, and what happens without the repair |
| `ghouls-n-ghosts/tools/maps.py SNAPSHOT` | Draws the maps of all five levels and compares them with the game |
| `ghouls-n-ghosts/tools/music.py SNAPSHOT` | Decodes the tunes |
| `ghouls-n-ghosts/tools/timing.py SNAPSHOT` | How long each part of an update takes |
| `bionic-commandos/tools/stage.py SNAPSHOT` | Decodes the first stage and compares it with the game |
| `bionic-commandos/tools/swing.py SNAPSHOT` | Compares the swing with its table of ten poses |
| `bionic-commandos/tools/beam.py SNAPSHOT` | Tearing with other waiting times |
| `robocop/tools/maps.py SNAPSHOT [STAGE]` | Decodes the maps, orders and enemies |
| `robocop/tools/timing.py SNAPSHOT` | Speed with and without the pause |
| `the-sentinel/tools/landscape.py SNAPSHOT [COUNT]` | Grows landscapes and codes and compares them with the game |
| `the-sentinel/tools/costs.py SNAPSHOT [LANDSCAPE ...]` | What the two tables cost and save |
| `the-hobbit/tools/pictures.py SNAPSHOT` | Draws all 22 pictures and compares them with the game |
| `the-hobbit/tools/idle.py SNAPSHOT [GAMES] [TURNS]` | Plays games in which the player only waits, and lists who dies |
| `lord-of-the-rings/tools/texts.py SNAPSHOT` | Decodes the dictionary, things and places, and counts what the packing saves |
| `lord-of-the-rings/tools/turn.py SNAPSHOT` | Where the time of one turn goes |
| `scuba-dive/tools/world.py SNAPSHOT [SEED] [SKILL] [OUT.png]` | Lets the game grow a world and draws all of it |
| `scuba-dive/tools/pace.py SNAPSHOT` | Speed at all four skills, with and without the wait |
| `shadowfire/tools/ship.py SNAPSHOT` | Decodes the rooms, the plan and the patrol routes, and checks them against each other |
| `shadowfire/tools/rounds.py SNAPSHOT [PICTURES]` | How fast the ship lives, and how much the guards move |
| `tau-ceti/tools/solids.py SNAPSHOT ROM` | Compares rebuilt painter, directions and robots with the game |
| `tau-ceti/tools/measure.py SNAPSHOT ROM` | Speed with and without a check for the field of view |
| `quazatron/tools/city.py SNAPSHOT ROM` | Draws the first view of all eight levels and compares it with the game |
| `quazatron/tools/duel.py SNAPSHOT ROM [DUELS]` | Runs a copy of the circuit duel beside the game |
| `rebelstar/tools/droids.py SNAPSHOT ROM [TURNS]` | Predicts every decision of the droids |
| `rebelstar/tools/shots.py SNAPSHOT ROM [SHOTS]` | Fires many shots and compares hits and end points |
| `chaos/tools/mind.py SNAPSHOT ROM [GAMES] [restore]` | Predicts the computer wizards and counts their dice |
| `chaos/tools/sight.py SNAPSHOT ROM [GAMES]` | Predicts every line of sight from the screen |
| `firefly/tools/world.py SNAPSHOT ROM` | Unpacks all 24 sectors and compares the painted picture with the game |
| `firefly/tools/timing.py SNAPSHOT ROM` | What happens when in an update, and the radar experiment |
| `robin-of-the-wood/tools/forest.py SNAPSHOT ROM` | Builds all 320 screens and compares them with the game |
| `robin-of-the-wood/tools/guards.py SNAPSHOT ROM [PICTURES]` | Predicts every step of the guards |
| `sherlock/tools/day.py SNAPSHOT ROM` | Lets a day pass and logs two characters and the trains |
| `sherlock/tools/words.py SNAPSHOT ROM` | Measures the packed dictionary and messages |
| `thanatos/tools/dragon.py SNAPSHOT ROM [ROUNDS]` | Puts the dragon together and compares it with the game |
| `thanatos/tools/heart.py SNAPSHOT ROM` | Where the time goes, and the rule for hits |
| `turbo-esprit/tools/city.py SNAPSHOT ROM [CITY]` | Prints a city with its traffic lights |
| `turbo-esprit/tools/routes.py SNAPSHOT ROM [CITY] [QUESTIONS]` | Compares the smugglers' route search with the game |

The scripts use fixed addresses, so they expect snapshots of the same versions as mine.
