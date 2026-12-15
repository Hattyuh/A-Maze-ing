"""mazegen - a reusable maze generator and solver.

Quick start::

    from mazegen import Grid, MazeGenerator, MazeSolver, DEFAULT_LOGO

    grid = Grid(20, 15)
    grid.setup_grid(DEFAULT_LOGO, (0, 0), (19, 14))
    MazeGenerator(grid, seed=42).generate_perfect((0, 0))
    solver = MazeSolver(grid)
    solver.solve((0, 0))
    print(solver.solution_directions)

See the package README for the full documentation.
"""

from .config_manager import DEFAULT_LOGO, InternalConfig, UserConfig
from .maze import Maze
from .maze_generator import MazeGenerator
from .maze_grid import Cell, Grid, Wall
from .maze_solver import MazeSolver

__all__ = [
    "DEFAULT_LOGO",
    "InternalConfig",
    "UserConfig",
    "Maze",
    "MazeGenerator",
    "Cell",
    "Grid",
    "Wall",
    "MazeSolver",
]
