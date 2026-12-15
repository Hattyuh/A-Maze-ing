# mazegen

`mazegen` is a reusable maze generator and solver. It produces:

- **perfect mazes**: exactly one path between any two cells, made with a
  recursive backtracker (randomised depth-first search);
- **braided mazes**: no dead ends and several loops, with corridors at most
  two cells wide.

Both kinds include an optional "42" made of fully closed cells. Mazes are
reproducible from a seed, and a shortest path is found with breadth-first
search.

Requires Python ≥ 3.10 and `pydantic` 2.

## Install

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

## Basic example

```python
from mazegen import DEFAULT_LOGO, Grid, MazeGenerator, MazeSolver

grid = Grid(20, 15)                           # width, height
grid.setup_grid(DEFAULT_LOGO, (0, 0), (19, 14))  # logo, entry (x, y), exit (x, y)

generator = MazeGenerator(grid, seed=42)      # seed=None -> random maze
generator.generate_non_perfect((0, 0))        # or generate_perfect((0, 0))

solver = MazeSolver(grid)
solver.solve((0, 0))
print(solver.solution_directions)             # e.g. 'SSEEESSSSSENNNE...'
```

## Custom parameters

| Parameter       | Where                                     | Meaning                                |
|-----------------|-------------------------------------------|----------------------------------------|
| width, height   | `Grid(width, height)`                     | Size in cells                          |
| entry, exit     | `grid.setup_grid(logo, entry, exit)`      | `(x, y)` cells                         |
| logo            | `grid.setup_grid(logo, ...)`              | Rows of `"0"`/`"1"`; `[]` for no logo  |
| centre rule     | `setup_grid(..., keep_centre_open=False)` | Let the logo cover the centre (perfect mazes) |
| seed            | `MazeGenerator(grid, seed)`               | Same seed → same maze                  |
| perfect or not  | `generate_perfect` / `generate_non_perfect` | Single path, or braided with loops   |

If the logo does not fit, or cannot avoid the entry, the exit and (with
`keep_centre_open`, the default) the centre, it is left out and a warning
is printed to stderr. `generate_non_perfect` guarantees at least 2 loops
when the grid allows it, and warns on stderr otherwise.

## Accessing the structure

- `grid.cells[y][x]` is a `Cell`. Its `pos` is `(x, y)`.
- `cell.walls` is a 4-bit int of **closed** walls: `Wall.NORTH=1`,
  `Wall.EAST=2`, `Wall.SOUTH=4`, `Wall.WEST=8`. So `f"{cell.walls:X}"` gives
  one hex digit per cell.
- `cell.is_wall_up(Wall.EAST)`, `cell.blocked` (a "42" cell), `cell.entry`,
  `cell.exit`.
- `grid.get_reachable_neighbors(cell)` returns the open passages as
  `(Wall, Cell)` pairs.

## Accessing the solution

- `solver.solution_path` is a `list[Cell]` from the start to the exit
  (empty if the exit cannot be reached).
- `solver.solution_directions` is a `str` of `N`/`E`/`S`/`W` letters.

## High-level `Maze` class

```python
from mazegen import Maze, UserConfig

config = UserConfig(width=30, height=20, entry=(0, 0), exit=(29, 19),
                    output_file="maze.txt", perfect=False, seed=7)
maze = Maze(config)                  # generated and solved immediately
maze.grid, maze.solver.solution_directions
print(maze.to_hex())                 # hex walls + entry, exit, path
maze.write_output_file()             # writes config.output_file
maze.update_user_config({"seed": 8})
maze.update_maze()                   # regenerate with the new settings
```

`UserConfig` validates its fields. Width and height must be between 1 and
200, entry and exit must be different cells inside the maze, and any
mistake raises `pydantic.ValidationError`.

## License

MIT, see `LICENSE.md`.
