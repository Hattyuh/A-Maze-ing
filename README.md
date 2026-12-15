*This project has been created as part of the 42 curriculum by bajankov, rkosa.*

# A-Maze-ing

## Description

A-Maze-ing is a maze generator written in Python. It reads a configuration
file, generates a random but reproducible maze, writes it to a file using a
hexadecimal wall encoding, and shows it in an interactive MiniLibX (MLX)
window.

Two kinds of maze can be generated:

- **Perfect** (`PERFECT=True`): exactly one path between any two cells, so
  exactly one path from entry to exit. There are no loops.
- **Playable** (`PERFECT=False`): a "braided" board meant for a
  Pac-Man-like game. Every corridor can be reached, the four corners and the
  centre are open, there are several independent loops, and there are no
  dead ends.

Every maze has a "42" drawn in its middle with fully closed cells, when the
maze is large enough for it.

The generation logic lives in the `mazegen` package, which is built as a
standalone, pip-installable wheel so it can be reused in later projects.

## Instructions

### Requirements

- Python 3.10 or newer
- A graphical session (X11) for the MLX window

### Installation

```bash
make install        # creates .venv and installs requirements.txt (pydantic, flake8, mypy, build, mlx)
```

### Running

```bash
make run                                # same as: .venv/bin/python3 a_maze_ing.py config.txt
.venv/bin/python3 a_maze_ing.py my.txt  # any other configuration file
```

The program generates a maze based on the configuration file, solves it and writes the results into the output file. After that it opens a new window for visualization.

| Key     | Action                                                  |
|---------|---------------------------------------------------------|
| `R`     | Generate a new maze (random seed), modifies output file |
| `P`     | Show / hide the shortest path                           |
| `C`     | Next color theme (walls, logo, path…)                   |
| `ESC`   | Quit (closing the window also quits)                    |

There are four available color themes: Techno, Japan, GT and MC. 
Each one sets its own colors for walls, the "42" cells, the entry, the exit and the path.

### Other Makefile rules

| Rule               | What it does                                                    |
|--------------------|-----------------------------------------------------------------|
| `make debug`       | Runs the program under `pdb`                                    |
| `make lint`        | `flake8 .` and `mypy` with the flags the subject requires       |
| `make lint-strict` | `flake8 .` and `mypy --strict`                                  |
| `make clean`       | Removes `__pycache__`, `.mypy_cache`, `.pytest_cache`           |

### Checking the output

The analysis script shipped with the subject checks wall coherence and the
perfect/playable mode:

```bash
python3 subject/maze_analyzer.py maze.txt
python3 subject/maze_analyzer.py maze.txt --max-dead-ends 0   # no-dead-end bonus
```

### Configuration file

There is one `KEY=VALUE` pair per line. Keys are case-insensitive, spaces
around `=` are ignored, commented lines (starting with `#`), and blank lines
are skipped. Inline comments and duplicated keys are invalid and causing either invalid syntax or duplication errors.

| Key           | Required | Format               | Example                | Meaning                                   |
|---------------|----------|----------------------|------------------------|-------------------------------------------|
| `WIDTH`       | yes      | integer, 1–200       | `WIDTH=20`             | Number of columns                         |
| `HEIGHT`      | yes      | integer, 1–200       | `HEIGHT=15`            | Number of rows                            |
| `ENTRY`       | yes      | `x,y`                | `ENTRY=0,0`            | Entry cell, inside the maze               |
| `EXIT`        | yes      | `x,y`                | `EXIT=19,14`           | Exit cell, inside the maze, ≠ entry       |
| `OUTPUT_FILE` | yes      | path                 | `OUTPUT_FILE=maze.txt` | Where the hex maze is written             |
| `PERFECT`     | yes      | `True` / `False`     | `PERFECT=True`         | Perfect maze or playable board            |
| `SEED`        | optional | integer or `None`    | `SEED=42`              | Same seed + same config → same maze       |

Any other key is ignored.

Default `config.txt`:

```
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
```

The program never shows a raw Python error. Instead it prints a clear
message on stderr and exits with a non-zero code:

| Problem                                                                                        | Exit code |
|------------------------------------------------------------------------------------------------|-----------|
| Wrong number of arguments                                                                      | 1         |
| Config file cannot be read                                                                     | 2         |
| Bad syntax (`KEY VALUE`, empty value) or a duplicate key                                       | 3         |
| Missing key, wrong type, size out of range, entry/exit out of bounds, entry == exit            | 4         |
| Output file cannot be written                                                                  | 5         |
| No graphical display, or the maze is too big for the screen (the output file is still written) | 6         |

If the maze is too small for the "42", or the "42" cannot be placed without
covering the entry, the exit or (in playable mode) the centre, a warning is
printed and the maze is generated without it.

### Window size

The window is sized from the maze, not from the screen. Cells are at most
40 px, and the window is capped at 1920×1080 and at the screen size.
`mlx_get_screen_size` reports the whole desktop (all monitors together), so
the cap keeps the window on one screen in multi-monitor setups. Bigger
mazes get smaller cells. If cells would drop below 4 px, the program exits
with code 6.

### Output file format

There is one hex digit per cell, one row per line. A set bit means the wall
is **closed**:

| Bit     | 0 (LSB) | 1    | 2     | 3    |
|---------|---------|------|-------|------|
| Wall    | North   | East | South | West |

After an empty line come the entry `x,y`, the exit `x,y`, and the shortest
path written with the letters `N E S W`. Every line ends with `\n`.

## Maze generation algorithm

**Perfect mazes use an iterative implementation of the recursive backtracking algorithm (randomized depth-first search):**

1. All cells start with four walls. The "42" is placed as close to the
   centre as possible without covering the entry or the exit (and, in
   playable mode, without covering every centre cell). Its cells are
   marked `blocked` and are never entered.
2. Start at the entry cell and push it onto a stack.
3. Look at the cell on top of the stack. If it has unvisited, non-blocked
   neighbors, pick one at random, knock down the wall between them, and
   push it. Otherwise pop.
4. When the stack is empty, every reachable cell has been visited exactly
   once. The result is a spanning tree of the grid, which is a perfect maze.

**Playable mazes start from that perfect maze and "braid" it:**

1. For every dead end (a cell with 3 walls), remove one random wall that
   leads to a normal (non-"42") cell. This opens loops and removes the dead
   end.
2. After each change, look for open 3×3 areas: a cell with no walls whose
   neighbors have no walls either. If one is found, close a random wall in
   it again. This keeps corridors at most 2 cells wide.
3. On very small grids, braiding can leave fewer than 2 loops. In that case
   random internal walls are opened (never creating a 3×3 area) until there
   are 2. A 2×2 grid cannot hold 2 loops, so a warning is printed instead.

**Solving uses breadth-first search** from the entry. It records each
cell's parent, then walks back from the exit, which gives a shortest path.
The path is then turned into `N/E/S/W` letters.

The same `random.Random(seed)` instance drives every random choice, so a
fixed `SEED` always gives the same maze.

### Why this algorithm

- The recursive back tracker is simple, fast (O(cells)), and easy to explain
  and debug. It makes long, winding corridors with few short branches, which
  looks good on screen.
- It always gives a perfect maze, so `PERFECT=True` needs no extra work.
  Using an explicit stack instead of recursion avoids Python's recursion
  limit on big mazes.
- "Perfect maze + remove dead ends" is the standard way to braid a maze. It
  reuses the same generator for both modes. Removing every dead end also
  meets the **no-dead-end bonus** (`--max-dead-ends 0` passes).

## Reusable code: the `mazegen` package

The whole `mazegen/` directory is reusable. Only `a_maze_ing.py` and
`maze_visualizer.py` are specific to this project. The package is built as
`mazegen-1.0.0-py3-none-any.whl` / `mazegen-1.0.0.tar.gz` at the repository
root.

| Class / module                | Role                                                            |
|-------------------------------|-----------------------------------------------------------------|
| `MazeGenerator`               | Carves a `Grid`: `generate_perfect()` / `generate_non_perfect()` |
| `MazeSolver`                  | BFS shortest path: `solution_path`, `solution_directions`        |
| `Grid`, `Cell`, `Wall`        | The maze structure (cells, wall bitmask, neighbours)             |
| `Maze`                        | Ties config + grid + generator + solver + output file together   |
| `config_manager`              | Config parsing and validation (pydantic models)                  |

### Building and installing the package

```bash
python3 -m venv venv && . venv/bin/activate
pip install build
python3 -m build --outdir .            # writes dist/mazegen-1.0.0-py3-none-any.whl and .tar.gz
pip install dist/mazegen-1.0.0-py3-none-any.whl
```
The package carries its own documentation (`mazegen/README.md`)

### Basic example

```python
from mazegen import DEFAULT_LOGO, Grid, MazeGenerator, MazeSolver

grid = Grid(20, 15)                               # custom size: width, height
grid.setup_grid(DEFAULT_LOGO, (0, 0), (19, 14))   # logo ([] = none), entry (x, y), exit (x, y)

generator = MazeGenerator(grid, seed=42)          # custom seed (None = random)
generator.generate_non_perfect((0, 0))            # or generate_perfect((0, 0))

solver = MazeSolver(grid)
solver.solve((0, 0))
print(solver.solution_directions)                 # 'SSEEESSSSSENNNESSSS...'
```

### Accessing the generated structure

- `grid.cells[y][x]` is a `Cell`.
- `cell.walls` is a 4-bit `int`: `Wall.NORTH=1`, `EAST=2`, `SOUTH=4`,
  `WEST=8`. A set bit means the wall is closed. This is the same encoding as
  the output file, so `f"{cell.walls:X}"` gives the hex digit.
- `cell.is_wall_up(Wall.EAST)` tells you whether that wall is closed.
  `cell.blocked` is `True` for cells of the "42". `cell.entry` and
  `cell.exit` mark the two endpoints. `cell.pos` is `(x, y)`.
- `grid.get_reachable_neighbors(cell)` lists the open passages from a cell
  as `(Wall, Cell)` pairs.

### Accessing a solution

- `solver.solution_path` is a `list[Cell]` from the entry to the exit.
- `solver.solution_directions` is a `str` of `N/E/S/W` letters.

### Using the high-level `Maze` class

`Maze` takes the same validated `UserConfig` the program uses. It generates
and solves the maze as soon as it is created:

```python
from mazegen import Maze, UserConfig

config = UserConfig(width=30, height=20, entry=(0, 0), exit=(29, 19),
                    output_file="out.txt", perfect=False, seed=7)
maze = Maze(config)
maze.grid, maze.solver.solution_directions
print(maze.to_hex())                  # the output-file text
maze.write_output_file()              # writes out.txt
maze.update_user_config({"seed": 8})
maze.update_maze()                    # regenerate with the new seed
```

## Team and project management

### Roles

- **rkosa**: Designed and implemented the core architecture, maze generation and solving algorithms, configuration management, the reusable mazegen package, and the initial version (v1.0) of the visualization.
- **bajankov**: Responsible for playtesting, bug fixing, analyzing crash reports, implementing fixes, and developing the second version (v2.0) of the visualization.

### Planning and how it evolved

The git history shows this timeline:

- **25 Nov**: repository set up; configuration handling started.
- **Early Dec**: config manager (parsing and pydantic validation), maze grid
  and DFS generator, BFS solver.
- **Up to 13 Dec**: output-file generation, the MLX visualiser with themes,
  and the refactor into the reusable `mazegen` package with its build
  configuration.

At the beginning, we wanted to create a program with a TUI, including a main menu and a settings menu. We wanted users to be able to modify and save the configuration while the program was running.
As the project progressed, we decided to simplify our original plan and focus on the mandatory requirements first. We separated the maze generation, solving, configuration handling and visualization into different components.
Instead of implementing a complex TUI, we created a graphical visualization using MiniLibX with simple keyboard controls.
Towards the end of the project, we focused on testing, fixing bugs, improving error handling and creating a reusable Python package.


### What worked well / what could be improved

#### What worked well:
- Separating the program into different classes made the code easier to maintain and extend.
- Using DFS for maze generation and BFS for finding the shortest path worked well.
- The maze analyzer helped us verify the correctness of the generated mazes.
- Creating a reusable Python package allowed us to separate the core functionality from the visualization.
- Simplifying our original plan helped us focus on the mandatory requirements.
#### What could be improved:
- Better communication and a clearer distribution of tasks within the team.
- More realistic planning and time management.
- Testing edge cases earlier during development instead of leaving most of the testing until the end.
- Writing documentation and docstrings alongside the implementation.
- Checking compatibility between different operating systems and Python versions earlier.

### Tools used

- **git / GitHub** for version control
- **pydantic** to validate the configuration
- **flake8** and **mypy** (`make lint`, `make lint-strict`) for style and type checking
- **build** / **setuptools** to package `mazegen`
- **MiniLibX (Python `mlx` binding)** for the graphical display
- The provided `maze_analyzer.py` to check the output files

## Advanced features

- **No-dead-end playable maze** (bonus): `PERFECT=False` removes every dead
  end, and `maze_analyzer.py --max-dead-ends 0` passes.
- **Colour themes**: four palettes, cycled with `C`. Each one includes its
  own colour for the "42".
- **Legend and on-screen controls** drawn in the window.
- **Optional `SEED` key** for reproducible mazes. Pressing `R` uses a new
  random seed.

## Resources

- Jamis Buck, *Mazes for Programmers* (Pragmatic Bookshelf, 2015), and his
  blog series on maze algorithms: <https://weblog.jamisbuck.org/2011/2/7/maze-generation-algorithm-recap>
- Wikipedia: [Maze generation algorithm](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
  and [Maze-solving algorithm](https://en.wikipedia.org/wiki/Maze-solving_algorithm)
- Wikipedia: [Breadth-first search](https://en.wikipedia.org/wiki/Breadth-first_search),
  [Spanning tree](https://en.wikipedia.org/wiki/Spanning_tree)
- Think Labyrinth: [Maze algorithms](https://www.astrolog.org/labyrnth/algrithm.htm),
  which covers "braid" mazes and dead-end removal
- [pydantic documentation](https://docs.pydantic.dev/latest/)
- [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [mypy documentation](https://mypy.readthedocs.io/), [flake8 documentation](https://flake8.pycqa.org/)

### How AI was used

- **Review**: Claude (Anthropic) checked the finished project.
  It ran `make lint`, generated many mazes with different seeds,
  sizes and modes, checked them with `maze_analyzer.py`, and tried invalid
  configuration files. It then listed the problems it found.
- **Fixes**: Claude also provided guidance for the fixes from that review:
  - crashes when the "42" cannot be placed or there is no display;
  - the size limit;
  - keeping the centre open in playable mode;
  - making `OUTPUT_FILE` and `PERFECT` mandatory;
  - docstrings everywhere and removing dead code;
  - the path toggle state in the visualiser.

  A second pass fixed more issues:
  - the window size on multi-monitor setups;
  - a crash on quit (`mlx_release` without destroying the window);
  - at least 2 loops on tiny playable mazes;
  - refusing an `OUTPUT_FILE` that would overwrite the `CONFIG_FILE`;
  - `make clean` reaching into `.venv`;

  The team reviewed every change and can explain it.
- **Documentation**: Claude wrote a first draft of this README and of
  `mazegen/README.md` from the code and the subject. The team reviewed and
  completed them.

### Known Issues
- When changing the color theme or regenerating the maze, the text in the visualization may occasionally be displayed incorrectly or partially disappear.
- This is a visual rendering issue and does not affect the maze generation or solving algorithms.
- The exact cause of the rendering issue has not yet been identified.
