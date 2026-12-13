from .maze_grid import Cell, Grid, Wall
from collections import deque


class MazeSolver:
    def __init__(self, grid: Grid) -> None:
        self.grid = grid
        self.solution_path: list[Cell] = []
        self.solution_directions: str = ""

    def solve(self, start_pos: tuple[int, int]) -> None:
        self.solution_path = []
        self.solution_directions = ""
        self._get_solution_path(start_pos)
        if self.solution_path:
            self._get_solution_directions(self.solution_path)

    def _get_solution_path(self, start_pos: tuple[int, int]) -> None:
        start_cell = self.grid.cells[start_pos[1]][start_pos[0]]
        queue: deque[Cell] = deque([start_cell])
        visited: set[Cell] = {start_cell}
        parents: dict[Cell, Cell | None] = {
            start_cell: None
        }
        while queue:
            cell: Cell = queue.popleft()
            if cell.exit:
                self.solution_path = self._reconstruct_path(cell, parents)
                return
            reachable_neighbors: list[tuple[Wall, Cell]] = (
                    self.grid.get_reachable_neighbors(cell)
            )
            for direction, neighbor in reachable_neighbors:
                if neighbor not in visited:
                    parents.update({neighbor: cell})
                    visited.add(neighbor)
                    queue.append(neighbor)
        self.solution_path = []

    def _get_solution_directions(self, path: list[Cell]) -> None:
        for i in range(len(path) - 1):
            current_cell: Cell = path[i]
            next_cell: Cell = path[i + 1]
            difference: tuple[int, int] = (
                next_cell.pos[0] - current_cell.pos[0],
                next_cell.pos[1] - current_cell.pos[1]
            )
            if difference == (0, -1):
                self.solution_directions += "N"
            elif difference == (1, 0):
                self.solution_directions += "E"
            elif difference == (0, 1):
                self.solution_directions += "S"
            elif difference == (-1, 0):
                self.solution_directions += "W"

    def _reconstruct_path(
            self,
            exit_cell: Cell,
            parents: dict[Cell, Cell | None]
    ) -> list[Cell]:
        path: list[Cell] = []
        cell: Cell | None = exit_cell
        while cell is not None:
            path.append(cell)
            cell = parents[cell]
        path.reverse()
        return path
