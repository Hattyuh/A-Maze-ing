from maze_grid import Cell, Grid, Wall
from random import Random


class MazeGenerator:
    def __init__(self, grid: Grid, seed: int | None) -> None:
        self.grid = grid
        self.seed = seed
        self.random_num_generator = Random(self.seed)

    def generate_perfect(self, start_pos: tuple[int, int]) -> None:
        start_cell = self.grid.cells[start_pos[1]][start_pos[0]]
        stack: list[Cell] = [start_cell]
        start_cell.visited = True
        while stack:
            cell: Cell = stack[-1]
            neighbors = self.grid.get_available_neighbors(cell)
            if neighbors:
                direction, neighbor = self.random_num_generator.choice(
                    neighbors
                )
                self.grid.connect_cells(cell, direction)
                neighbor.visited = True
                stack.append(neighbor)
            else:
                stack.pop()

