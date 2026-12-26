# Digital archaeology

Archaeologists study how the pyramids were built. This project does the same for old computer games: it takes the finished programs apart to learn how they did so much with so little.

Each game has its own report: a top list of the cleverest techniques, with interactive pages that show how they work.

**[Open the site](https://villekrumlinde.github.io/zx-spectrum-archaeology/)**

## The games

### 1. [Ghosts 'n Goblins](https://villekrumlinde.github.io/zx-spectrum-archaeology/ghosts-n-goblins/) (ZX Spectrum, 1986)

[![The game painting one frame. Blue is the old picture, the yellow line is the TV beam.](ghosts-n-goblins/img/painting.gif)](https://villekrumlinde.github.io/zx-spectrum-archaeology/ghosts-n-goblins/)

A scrolling game that repaints the screen in full view, timed by a stopwatch made of guesses. Its map is a program, and its physics is written by the renderer.

### 2. [Bubble Bobble](https://villekrumlinde.github.io/zx-spectrum-archaeology/bubble-bobble/) (ZX Spectrum, 1987)

[![Four levels with striped platforms, enemies and floating bubbles](bubble-bobble/img/levels.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/bubble-bobble/)

A busy two-player game where one byte per cell is wall, wind and bubble at once. Eighty levels fit in six kilobytes, and a jump is a list of 32 numbers.

### 3. [Head over Heels](https://villekrumlinde.github.io/zx-spectrum-archaeology/head-over-heels/) (ZX Spectrum, 1987)

[![An isometric room with a wire-mesh wall across a tiled floor](head-over-heels/img/room.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/head-over-heels/)

A solid 3D world where everything passes correctly behind everything else. It has no stored background, and its 301 rooms fit in five kilobytes.

### 4. [Fairlight II](https://villekrumlinde.github.io/zx-spectrum-archaeology/fairlight-2/) (ZX Spectrum 128K, 1986)

[![An isometric garden with a brick wall, an arched door and a tree](fairlight-2/img/first-room.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/fairlight-2/)

An adventure with its own programming language inside. Its 72 rooms are small programs that draw lines and fill them with patterns.

### 5. [Flying Shark](https://villekrumlinde.github.io/zx-spectrum-archaeology/flying-shark/) (ZX Spectrum, 1987)

[![A scrolling landscape seen from above, between two score panels](flying-shark/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/flying-shark/)

Smooth scrolling by moving a single instruction, and a picture that never tears because the game wastes time on purpose.

### 6. [Cobra](https://villekrumlinde.github.io/zx-spectrum-archaeology/cobra/) (ZX Spectrum, 1986)

[![Cobra runs in front of a cyan brick building at night, with a panel of boxing gloves, a cobra and two fists below](cobra/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/cobra/)

A landscape that is really a program, written a few steps ahead while you walk. It scrolls in full colour without tearing, because the game overhears where the TV beam is.

### 7. [Commando](https://villekrumlinde.github.io/zx-spectrum-archaeology/commando/) (ZX Spectrum, 1985)

[![A lone soldier in black next to a wall of blue sandbags on yellow ground, with green palm trees and an enemy in blue](commando/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/commando/)

A battlefield 90 screens long where the ground is never drawn, and graphics that repair themselves after every interrupt that damages them.

### 8. [Green Beret](https://villekrumlinde.github.io/zx-spectrum-archaeology/green-beret/) (ZX Spectrum, 1986)

[![A military base under a cyan sky: a soldier on the roof of a steel bridge, others running on the two floors below](green-beret/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/green-beret/)

Smooth colour scrolling and sprites that never flicker, drawn straight onto the visible screen just behind the TV beam. Four whole stages are written as tiny programs.

### 9. [Mikie](https://villekrumlinde.github.io/zx-spectrum-archaeology/mikie/) (ZX Spectrum, 1985)

[![A classroom with a red floor and yellow desks with pupils, and two black figures walking between them](mikie/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/mikie/)

A school chase where the furniture knows how far away it is, and a figure is erased, drawn and repaired in a single step.

### 10. [Starquake](https://villekrumlinde.github.io/zx-spectrum-archaeology/starquake/) (ZX Spectrum, 1985)

[![A cave with cyan rock walls and a green lift shaft, a round white hero, and strange creatures floating about](starquake/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/starquake/)

A planet of 512 rooms at 12 bytes each. The colours on screen are the collision map, and the creatures are bred from random genes as you walk in.

### 11. [Starstrike II](https://villekrumlinde.github.io/zx-spectrum-archaeology/starstrike-2/) (ZX Spectrum, 1986)

[![View from a cockpit: a laser fires while a shaded five-sided space station hangs among yellow stars](starstrike-2/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/starstrike-2/)

Solid 3D on a processor that can't multiply or divide. Shapes are built by going halfway between the corners of a box, and perspective is a subtraction.

### 12. [Terra Cresta](https://villekrumlinde.github.io/zx-spectrum-archaeology/terra-cresta/) (ZX Spectrum, 1986)

[![A yellow desert meets a grey airfield seen from above, with enemy craft flying down, next to a score panel](terra-cresta/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/terra-cresta/)

A smooth shooter whose long journey comes from one small map, flown over sixteen times through different windows.

### 13. [Uridium](https://villekrumlinde.github.io/zx-spectrum-archaeology/uridium/) (ZX Spectrum, 1986)

[![A small round fighter with a black shadow flies over a huge cyan spaceship seen from above, with enemy craft, gun turrets and a blue hatch](uridium/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/uridium/)

A giant spaceship races past at any speed for the same price, because every shifted tile was made before take-off. The picture is a list that runs itself.

### 14. [Space Harrier](https://villekrumlinde.github.io/zx-spectrum-archaeology/space-harrier/) (ZX Spectrum, 1986)

[![A man flies over a green and blue chequered plain under a magenta sky, with saucers, a bush and other shapes of different sizes coming towards him and mountains on the horizon](space-harrier/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/space-harrier/)

A chequered floor with no squares in it, monsters that a program shrinks to every size, and a cheat code that fools the game's own guard.

### 15. [Batman](https://villekrumlinde.github.io/zx-spectrum-archaeology/batman/) (ZX Spectrum, 1986)

[![An isometric room in light blue: Batman stands on a tiled floor between two brick walls and two pairs of pillars](batman/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/batman/)

A solid cave of 151 rooms where every door is found by arithmetic and a saved game fits in four bytes. Three quarters of the code went on to Head over Heels.

### 16. [Zynaps](https://villekrumlinde.github.io/zx-spectrum-archaeology/zynaps/) (ZX Spectrum, 1987)

[![A yellow fighter flies past a red rock with magenta crystals, towards white rockets, a cyan satellite and two yellow asteroids, above a blue control panel](zynaps/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/zynaps/)

A full-colour landscape glides by while the screen is hardly ever cleaned: old dots are hidden as black on black. The giant enemies live in the landscape's memory.

### 17. [Nebulus](https://villekrumlinde.github.io/zx-spectrum-archaeology/nebulus/) (ZX Spectrum, 1987)

[![A round brick tower in white on black, with ledges sticking out on both sides, a small round creature in the middle and two floating eyes](nebulus/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/nebulus/)

A stone tower that turns smoothly, made from 96 bytes of bricks. The game keeps the picture steady by making silence take as long as sound.

### 18. [Enduro Racer](https://villekrumlinde.github.io/zx-spectrum-archaeology/enduro-racer/) (ZX Spectrum, 1987)

[![A motorbike seen from behind on a green road that bends to the left, with two rival riders leaning over, large trees at the roadside and mountains under a cyan sky](enduro-racer/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/enduro-racer/)

A motorbike race whose road is only two edges, whose hills come from one small table, and whose damaged tables are repaired by their position.

### 19. [Ghouls 'n' Ghosts](https://villekrumlinde.github.io/zx-spectrum-archaeology/ghouls-n-ghosts/) (ZX Spectrum 128K, 1989)

[![A knight in his underwear jumps beside a dead tree with a vulture on a branch, between ruined walls and a gravestone](ghouls-n-ghosts/img/play.png)](https://villekrumlinde.github.io/zx-spectrum-archaeology/ghouls-n-ghosts/)

The level map is made of processor instructions. Before each update the game turns it into eleven short programs, and runs them to paint the whole scene.

*More games to follow.*

## Viewing the reports

The reports are online at **[villekrumlinde.github.io/zx-spectrum-archaeology](https://villekrumlinde.github.io/zx-spectrum-archaeology/)**. To read them offline, download the project and open `index.html` in a browser.

## What is in here

| Path | Contents |
|---|---|
| `index.html` | The list of games |
| `style.css`, `nav.js` | Look and navigation, shared by every report |
| `demo.js` | Drawing helpers for the demos of games 3 to 19 |
| `tools/` | A scriptable Spectrum emulator, used for games 3 to 19. See [its README](tools/README.md) |
| `ghosts-n-goblins/`, `bubble-bobble/`, `head-over-heels/`, `fairlight-2/`, `flying-shark/`, `cobra/`, `commando/`, `green-beret/`, `mikie/`, `starquake/`, `starstrike-2/`, `terra-cresta/`, `uridium/`, `space-harrier/`, `batman/`, `zynaps/`, `nebulus/`, `enduro-racer/`, `ghouls-n-ghosts/` | One report per game |
| `tools/` in each game's folder | The analysis scripts for that game. How to run them: [Ghosts 'n Goblins](ghosts-n-goblins/README.md#tools), [Bubble Bobble](bubble-bobble/METHOD.md), [the others](tools/README.md) |

Plain HTML, CSS and JavaScript, with no build step.

**To add a game:** make a folder for it, link `../style.css` and `../nav.js` from its pages, call `siteNav([...])` with its page list (see `flying-shark/js/pages.js`), and add it to `index.html` and this file.

## Credits

The games belong to their rights holders and are not included. Graphics and short data excerpts are shown for commentary. The starting points for the first two were the emix8.org articles on [Ghosts 'n Goblins](https://www.emix8.org/ggdisasm/) and [Bubble Bobble](https://www.emix8.org/bbdisasm/). Kevin Edwards published the Bubble Bobble source fragment that the second one discusses.
