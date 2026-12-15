"""Shortest-path solver for a carved maze."""

from collections import deque

from .maze_grid import Cell, Grid

DIRECTION_LETTERS: dict[tuple[int, int], str] = {
    (0, -1): "N",
    (1, 0): "E",
    (0, 1): "S",
    (-1, 0): "W",
}


class MazeSolver:
    """Find a shortest path from a start cell to the exit cell.

    Attributes:
        grid: The carved grid.
        solution_path: Cells from the start to the exit, both included;
            empty if the exit is unreachable.
        solution_directions: The same path as ``N``/``E``/``S``/``W``.
    """

    def __init__(self, grid: Grid) -> None:
        """Prepare a solver for ``grid``.

        Args:
            grid: A grid that has already been carved.
        """
        self.grid = grid
        self.solution_path: list[Cell] = []
        self.solution_directions: str = ""

    def solve(self, start_pos: tuple[int, int]) -> None:
        """Compute a shortest path from ``start_pos`` to the exit.

        Args:
            start_pos: The ``(x, y)`` start cell, usually the entry.
        """
        self.solution_path = self._get_solution_path(start_pos)
        self.solution_directions = self._get_solution_directions(
            self.solution_path
        )

    def _get_solution_path(self, start_pos: tuple[int, int]) -> list[Cell]:
        """Breadth-first search; return the path to the exit, or ``[]``."""
        start_cell = self.grid.cells[start_pos[1]][start_pos[0]]
        queue: deque[Cell] = deque([start_cell])
        parents: dict[Cell, Cell | None] = {start_cell: None}
        while queue:
            cell: Cell = queue.popleft()
            if cell.exit:
                return self._reconstruct_path(cell, parents)
            for _, neighbor in self.grid.get_reachable_neighbors(cell):
                if neighbor not in parents:
                    parents[neighbor] = cell
                    queue.append(neighbor)
        return []

    @staticmethod
    def _get_solution_directions(path: list[Cell]) -> str:
        """Turn a list of adjacent cells into ``N``/``E``/``S``/``W``."""
        letters: list[str] = []
        for current_cell, next_cell in zip(path, path[1:]):
            difference: tuple[int, int] = (
                next_cell.pos[0] - current_cell.pos[0],
                next_cell.pos[1] - current_cell.pos[1]
            )
            letters.append(DIRECTION_LETTERS[difference])
        return "".join(letters)

    @staticmethod
    def _reconstruct_path(
            exit_cell: Cell,
            parents: dict[Cell, Cell | None]
    ) -> list[Cell]:
        """Walk the BFS parents back from the exit to the start."""
        path: list[Cell] = []
        cell: Cell | None = exit_cell
        while cell is not None:
            path.append(cell)
            cell = parents[cell]
        path.reverse()
        return path
