# mazegen

Random maze generator with a "42" in the centre and a shortest path solver.
It needs Python 3.10 or later and has no dependencies.

## Install

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

## Basic example

```python
from mazegen import MazeGenerator

maze = MazeGenerator(11, 9, (0, 0), (10, 8), seed=42)
maze.generate()

for row in maze.cells:
    print("".join(f"{cell:X}" for cell in row))
print(maze.solve())
```

## Parameters

| Parameter | Type | Meaning |
|---|---|---|
| `width` | `int` | Number of columns |
| `height` | `int` | Number of rows |
| `entry` | `tuple[int, int]` | Entry cell, as `(x, y)` |
| `exit_` | `tuple[int, int]` | Exit cell, as `(x, y)` |
| `perfect` | `bool` | `True`: no loops. `False` (default): with loops and few dead ends |
| `seed` | `int` or `None` | The same seed gives the same mazes. `None` (default): different every time |

`(0, 0)` is the top left cell, and `y` grows downwards.

Call `generate()` again to get a new maze with the same parameters.

## Maze structure

`maze.cells` is a list of rows, read as `maze.cells[y][x]`. Each cell is a
number from 0 to 15, the sum of its closed walls:

| North | East | South | West |
|---|---|---|---|
| 1 | 2 | 4 | 8 |

```python
east_is_closed = bool(maze.cells[0][0] & 2)
```

`maze.pattern` is the set of `(x, y)` cells that draw the "42". They are fully
closed. If the maze is smaller than 9x7, the "42" is left out, a message is
printed and the set is empty.

## Solution

`maze.solve()` returns the shortest path from the entry to the exit as text,
using the letters `N`, `E`, `S` and `W`. Call it after `generate()`.

## Errors

A `ValueError` is raised if:

- the width or the height is under 1, or under 7 when `perfect` is `False`
  (smaller mazes may not have room for two loops)
- the entry or the exit is outside the maze or inside the "42"
- the entry and the exit are the same cell
