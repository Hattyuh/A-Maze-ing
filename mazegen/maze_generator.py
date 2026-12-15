"""Maze carving: recursive backtracker, plus dead-end removal (braiding)."""

import sys
from random import Random

from .maze_grid import Cell, Grid, Wall


MIN_LOOPS: int = 2


class MazeGenerator:
    """Carve passages into a ``Grid``.

    All random choices come from one ``random.Random`` seeded with
    ``seed``, so the same grid and seed always give the same maze.

    Attributes:
        grid: The grid being carved.
        seed: The seed, or ``None`` for a random one.
        random_num_generator: The random number generator used.
    """

    def __init__(self, grid: Grid, seed: int | None = None) -> None:
        """Prepare a generator for ``grid``.

        Args:
            grid: A grid already set up with ``Grid.setup_grid``.
            seed: Seed for reproducible mazes, ``None`` for a random one.
        """
        self.grid = grid
        self.seed = seed
        self.random_num_generator = Random(self.seed)

    def generate_perfect(self, start_pos: tuple[int, int]) -> None:
        """Carve a perfect maze with an iterative recursive backtracker.

        Every non-"42" cell is reached exactly once, so the result is a
        spanning tree: exactly one path between any two cells.

        Args:
            start_pos: The ``(x, y)`` cell to start carving from.
        """
        start_cell = self.grid.cells[start_pos[1]][start_pos[0]]
        stack: list[Cell] = [start_cell]
        start_cell.visited = True
        while stack:
            cell: Cell = stack[-1]
            neighbors = self.grid.get_available_neighbors(cell)
            if not neighbors:
                stack.pop()
                continue
            direction, neighbor = self.random_num_generator.choice(neighbors)
            self.grid.connect_cells(cell, direction)
            neighbor.visited = True
            stack.append(neighbor)

    def generate_non_perfect(self, start_pos: tuple[int, int]) -> None:
        """Carve a braided maze: a perfect maze without its dead ends.

        Each dead end gets one random extra wall opened. Whenever that
        creates a 3x3 open area, a wall is closed again inside it, so
        corridors stay at most two cells wide. On very small grids, extra
        walls are then opened until there are ``MIN_LOOPS`` loops; if the
        grid is too small for that, a warning is printed to stderr.

        Args:
            start_pos: The ``(x, y)`` cell to start carving from.
        """
        self.generate_perfect(start_pos)
        for cell in self.grid.get_dead_ends():
            if not cell.is_dead_end():
                continue
            removable_walls = self.grid.get_removable_walls(cell)
            if not removable_walls:
                continue
            direction: Wall = self.random_num_generator.choice(
                removable_walls
            )
            self.grid.connect_cells(cell, direction)
            open_areas: list[Cell] = self.grid.get_open_areas(
                self.grid.get_open_cells()
            )
            if open_areas:
                self.correct_open_areas(open_areas)
        self._ensure_loops(MIN_LOOPS)

    def _ensure_loops(self, min_loops: int) -> None:
        """Open random walls until the maze has ``min_loops`` loops.

        A wall is only kept open if it does not create a 3x3 open area.
        """
        if self.grid.count_loops() >= min_loops:
            return
        candidates = self.grid.get_internal_walls()
        self.random_num_generator.shuffle(candidates)
        while self.grid.count_loops() < min_loops and candidates:
            cell, direction = candidates.pop()
            self.grid.connect_cells(cell, direction)
            if self.grid.get_open_areas(self.grid.get_open_cells()):
                self.grid.disconnect_cells(cell, direction)
        if self.grid.count_loops() < min_loops:
            print(
                f"Warning: the maze is too small for {min_loops} "
                "independent routes",
                file=sys.stderr
            )

    def correct_open_areas(self, open_areas: list[Cell]) -> None:
        """Close one random wall in each 3x3 open area until none remain.

        Args:
            open_areas: Centres of the 3x3 open areas, as returned by
                ``Grid.get_open_areas``.
        """
        new_open_areas: list[Cell] = open_areas
        for center in open_areas:
            if center not in new_open_areas:
                continue
            direction = self.random_num_generator.choice(list(Wall))
            self.grid.disconnect_cells(center, direction)
            new_open_areas = self.grid.get_open_areas(
                self.grid.get_open_cells()
            )
            if not new_open_areas:
                return
