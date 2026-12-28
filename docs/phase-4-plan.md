# Phase 4 design and verification plan

Pac-Man must collect all food in the maze of a given game without touching a ghost. No person steers. An A* search written for this task finds every move.

[Assignment](https://freezing-mask-af3.notion.site/Practical-Assignment-37cd52f73f1a80dd9cfde4396ab2d31f#37cd52f73f1a81338d54df9cad680d3c) · [Code skeleton](https://github.com/hbokmann/Pacman/blob/e7a32a598e069e46fe200fe074a332a5d6f3ab33/pacman.py)

**Status:** the maze and the ghosts are complete. The search, the full game and the demo script are still planned.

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

Because the routes never react to Pac-Man, `trace_ghosts` can list the place of every ghost at every later tick. The search will use this list to avoid them.

## Planned next

1. **Search:** A* with `f = g + h`, the Manhattan distance as `h` and a min-heap. It is tested on a 3 × 3 grid first and compared with a breadth-first search. Then it also counts the ticks, so it can plan around moving ghosts.
2. **Game:** plan, take one step and plan again until no food is left. The settings of the search get their own `config.json`.
3. **Demo:** a script that shows the whole game without keyboard input and can save it as a file.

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

An arrow points from a part to one that uses it or its result. `blueprint_file` reads the walls and routes, `parsing` turns JSON values into typed rows, and `blueprint_checks` refuses a maze that the game cannot use. `geometry` compares places in pixels. `maze` finds the cells, the exits of each cell and the food. `patrols` moves the ghosts. The data types live in `shapes`, `ghosts` and `layout`, and the fixed measures in `rules`.

Phase 4 has its own folder. It reads JSON with the reader of Phase 2 and uses the same error type, style checker and coverage settings, so none of them exists a third time. `mypy.ini` and `pytest.ini` name that folder. It needs no package beyond those of Phase 2.

## Checks

The unit tests compare the food with the rules of the skeleton and the ghosts with steps worked out by hand. They also check walls that touch, walls that overlap by one pixel, the closed gate and wrong input files.

A separate script ran the unchanged skeleton with a stand-in for Pygame. All four ghosts were in the same place at each of 20,000 ticks, the 209 dots were the same, and its player could enter exactly the same cells in all 852 possible steps. The script is not part of the repository. Two unit tests keep numbers from this run: the places of the ghosts after 400 ticks and the sums of all their places until then.
