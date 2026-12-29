# Phase 4 design and verification plan

Pac-Man must collect all food in the maze of a given game without touching a ghost. No person steers. An A* search written for this task finds every move.

[Assignment](https://freezing-mask-af3.notion.site/Practical-Assignment-37cd52f73f1a80dd9cfde4396ab2d31f#37cd52f73f1a81338d54df9cad680d3c) · [Code skeleton](https://github.com/hbokmann/Pacman/blob/e7a32a598e069e46fe200fe074a332a5d6f3ab33/pacman.py)

**Status:** the maze, the ghosts, the search, the full game and the demo script are complete.

## What comes from the skeleton

The assignment names a small Pygame program as the skeleton. It is one file that opens a window, plays music, reads the keyboard and starts the game as soon as it is loaded. This phase splits its rules into small modules without Pygame.

`phase_4/maze.json` holds the data of the skeleton: the walls, the gate, the start of Pac-Man and the start and route of each ghost. The skeleton has no license, so its images, its music and its program file are not part of this repository. The demo draws its own shapes.

| Rule of the skeleton | Module |
| --- | --- |
| Lists of walls, gate and ghost routes | `maze.json`, read by `blueprint_file` and checked by `blueprint_checks` |
| Arrow keys that change the speed | `directions`, an enum with the four moves |
| `Player.update`, which undoes a step into a wall or the gate | `geometry` and `maze` |
| The loop that places the food | `maze` |
| `Ghost.changespeed`, and `Player.update` without the gate | `patrols` |

## Walls and food

The skeleton counts in pixels. Pac-Man and the ghosts are 32 pixels wide and high, and one step of Pac-Man is 30 pixels long. Every place that Pac-Man can reach therefore lies on a grid of 19 × 19 cells.

A cell is free when Pac-Man fits there without touching a wall or the gate. A step is shorter than Pac-Man is wide, so a wall between two cells would also touch Pac-Man in one of them. Two neighboring free cells are therefore always connected. Walls that only share an edge with Pac-Man do not block, as in Pygame.

In the skeleton, Pac-Man stands still while no key is pressed. This design leaves that out: the only moves are north, south, east and west. A trial before the design cleared the maze without waiting, and a fifth move would only make the search larger.

This leaves 213 free cells. Three of them lie in the house of the ghosts, where the gate keeps Pac-Man out. One is the start. The other 209 hold food, exactly like in the skeleton.

## Ghosts

The four ghosts do not chase Pac-Man. Each one repeats a fixed route, a list of legs with a speed and a number of repeats. Walls stop a ghost, but the gate does not. Most steps are 15 pixels long, so a ghost often stands between two cells. Ghosts therefore keep their place in pixels.

The skeleton moves its route counter once per tick, but reads the speed one place ahead of the counter. The first leg therefore takes two steps less than the same leg would later. `patrols` keeps this detail, because without it every later place would be wrong. After its last leg, Clyde goes on with the third leg. The others start again with the first one.

Because the routes never react to Pac-Man, `trace_ghosts` can list the place of every ghost at every later tick. The search uses this list to avoid them.

## Search

A* keeps a list of open nodes and always continues with the most promising one:

```text
f = g + h
g = steps from the start to this node
h = estimated steps from this node to the nearest food
```

`h` is the Manhattan distance: the difference in rows plus the difference in columns. Pac-Man moves only in these four directions, and every step costs 1. Walls and ghosts can make the real way longer, but never shorter. The estimate is therefore never too high. One step also changes it by at most 1, so A* already knows the best way to a node when it closes it. Without this second rule, a closed node could keep a way that is too long. With both rules, the first food that A* takes from the list has a shortest way.

An immutable priority queue orders paths by smallest `f`, then smallest `h`, then insertion order. Binary search finds the insertion point. Each update produces a new tuple and a read-only map of best costs. An older, more expensive path is skipped. The consistent heuristic ensures a node is expanded at most once. Copying tuples costs more for large frontiers. The maze uses a bounded search horizon. A bounded cache reuses exact contact results for identical relative motions.

This is the test on a 3 × 3 grid before the search met the real maze. `S` is the start, `F` the food and `#` a wall:

```text
S # F
. . .
. . .
```

| Cell (row, column) | g | h | f |
| --- | ---: | ---: | ---: |
| (0, 0) | 0 | 2 | 2 |
| (1, 0) | 1 | 3 | 4 |
| (1, 1) | 2 | 2 | 4 |
| (1, 2) | 3 | 1 | 4 |
| (0, 2) | 4 | 0 | 4 |

A* expands exactly these cells. The cells in the bottom row have `f = 6` and stay open.

`search` knows nothing about Pac-Man. A task tells it the start, the possible steps, the estimate and the goal. The small grid and the real maze use the same code.

## Ghosts in the search

A cell can be dangerous now and safe three ticks later. A node of the search is therefore a cell together with a tick. Pac-Man can come back to the same cell at a later tick, for example to let a ghost pass.

**Contact.** Both actors move at a steady speed during a tick. `contact` calculates when they overlap from left to right and when they overlap from top to bottom. If both happen at the same moment, they touch. The skeleton looks only at the end of a tick and can miss two actors that pass through each other. This rule is stricter. Fractions keep the times exact. An actor is wider than a step, so a ghost also blocks the cells next to its own.

**Traps.** Food can lie in a place where the ghosts then close every way out. Such food does not count as a goal yet. After taking it, Pac-Man must have a safe way for the next 8 ticks. Without this rule, Pac-Man has no safe step left at tick 229, with 39 dots still in the maze. The last food needs no way out, because the game ends there.

**Limits.** `phase_4/config.json` sets how far the search looks:

| Setting | Value | Reason |
| --- | ---: | --- |
| `horizon` | 60 | The most ticks of one plan. The longest shortest way in the maze has 38 steps, so there is room for detours. The longest plan in the game had 34 steps. |
| `escape` | 8 | The ticks that must stay safe after taking food. Values from 0 to 5 end in a trap at tick 228 or 229. The tested values from 6 to 20 all clear the maze in 324 ticks. |

Both values must be between 1 and 200, because some functions call themselves once per tick and Python limits such nested calls.

If no food can be reached within the horizon, the path is empty. A* finds the nearest food each time. It does not promise the shortest way through all food.

## Game

`game` repeats three steps until no food is left:

1. Plan a safe way to the nearest food.
2. Take only the first step of that way.
3. Remove the food in the new cell.

Planning again after every step costs little: the plans of a whole game take a few seconds together. The rest of an old plan stays possible, because the ghosts keep to their routes. Every new plan is therefore at least one step shorter until Pac-Man eats something, so it cannot walk in circles forever.

A game also ends if no safe way exists or after 1,000 ticks. The ghosts are traced in advance for that time and for the longest look ahead of one search. With the saved settings Pac-Man eats all 209 dots in 324 ticks and touches no ghost.

## Demo

`demo.py` starts the demo. No key is needed at any time.

| Command | What happens |
| --- | --- |
| `python phase_4/demo.py` | A window shows the whole game and closes by itself. This took about 40 seconds on the development computer. |
| `python phase_4/demo.py --save` | No window opens. The game is saved as `pac_man.gif` in a new folder under `outputs/phase_4/`. |

The game is played first and shown afterwards, so the drawing cannot change a move. Each tick has two pictures, one at its start and one in the middle. The actors move evenly between two places, as in the check for contacts. The green line is the current plan of A*, from Pac-Man to the next food. The last picture stays for two seconds in the file. [phase_4/results](../phase_4/results) holds a saved game.

At the end the script writes the number of moves and dots. If food is left, it ends with an error. The window has no buttons, and keys do nothing in it. Closing it early only ends the pictures. The result is still written.

All shapes are drawn with Matplotlib. The window needs Tk, which comes with Python on Windows. Without a screen, the script ends with an error that names `--save`.

## Components

```mermaid
flowchart LR
    J[maze.json] --> F[blueprint_file]
    P[parsing] --> F
    C[blueprint_checks] --> F
    G[geometry] --> C
    G --> M[maze]
    D[directions] --> M
    G --> R[patrols]
    F --> M
    F --> R
```

The search builds on these parts:

```mermaid
flowchart LR
    M[maze] --> S[safety]
    G[geometry] --> S
    R[patrols] --> S
    K[contact] --> S
    S --> F[food_search]
    H[heuristic] --> F
    L[config_file] --> F
    F --> A[search]
    A --> P[game]
    M --> P
    R --> P
```

The demo shows the finished game:

```mermaid
flowchart LR
    P[game] --> F[frames]
    S[safety] --> F
    G[geometry] --> F
    G --> C[scene]
    F --> C
    M[maze_plot] --> C
    A[actor_plots] --> C
    C --> B[playback]
    B --> H[showcase]
    F --> H
    P --> H
    J[blueprint_file] --> H
    L[config_file] --> H
    H --> D[demo.py]
```

An arrow points from a part to one that uses it or its result. `blueprint_file` reads the walls and routes, `parsing` turns JSON values into typed rows, and `blueprint_checks` refuses a maze that the game cannot use. `geometry` compares places in pixels. `maze` finds the cells, the exits of each cell and the food. `patrols` moves the ghosts. `contact` finds out whether two actors touch during a tick, and `safety` lists the steps without a contact and looks for a way out. `heuristic` estimates the distance. `food_search` describes the task, `config_file` reads its limits, and `search` solves it with A*. `game` plans and moves until the food is gone. `frames` turns the game into pictures without drawing them. `maze_plot` draws the walls, `actor_plots` draws Pac-Man and the ghosts, and `scene` puts them together. `playback` shows the pictures in a window or saves them. `showcase` runs these steps, and `demo.py` only starts it. The data types live in `shapes`, `ghosts`, `layout`, `motion`, `graph`, `world`, `film` and `look`, the fixed measures of the maze and the file names in `rules`, the fixed values of the search in `bounds` and the colors and sizes in `scene_style`.

Phase 4 has its own folder. It reads JSON with the reader of Phase 2 and uses the same error type, style checker and coverage settings, so none of them exists a third time. `mypy.ini` and `pytest.ini` name that folder. It needs no package beyond those of Phase 2.

## Checks

The unit tests compare the food with the rules of the skeleton and the ghosts with steps worked out by hand. They also check walls that touch, walls that overlap by one pixel, the closed gate and wrong input files. They solve all 128 ways to put walls on the 3 × 3 grid and compare the lengths with a breadth-first search. Contacts, traps, the horizon and a way back to let a ghost pass are checked in a short corridor. One test plays the whole game. It checks that every move goes to an open neighbor and compares the distance to each ghost after every pixel of every move.

For the demo, the tests check the place of every actor in a short game, the shapes and colors, a window that is closed early, a computer without a screen, the pictures in a saved file and the start of the script from another folder. How the pictures look was checked by eye.

A separate script ran the unchanged skeleton with a stand-in for Pygame. All four ghosts were in the same place at each of 20,000 ticks, the 209 dots were the same, and its player could enter exactly the same cells in all 852 possible steps. Two unit tests keep numbers from this run: the places of the ghosts after 400 ticks and the sums of all their places until then.

A second script compared 40,000 random pairs of movements with another way to find contacts. It also followed the plans from the start until all food was gone. Each of the 324 plans was as short as the one from a breadth-first search with its own rules for walls, ghosts and traps. A third script sent the 324 moves as key presses to the unchanged skeleton, again with a stand-in for Pygame. Pac-Man and the ghosts were in the same places after each of the first 323 ticks. After the last one the skeleton counted 209 of 209 dots and reported a win. With one wrong move in the middle it reported the end of the game instead. The three scripts are not part of the repository.
