from .maze_grid import Cell, Grid, Wall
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

    def generate_non_perfect(self, start_pos: tuple[int, int]) -> None:
        self.generate_perfect(start_pos)
        dead_ends: list[Cell] = self.grid.get_dead_ends()
        for cell in dead_ends:
            if not cell.is_dead_end():
                continue
            removable_walls = self.grid.get_removable_walls(cell)
            if removable_walls:
                direction: Wall = (
                        self.random_num_generator.choice(
                            removable_walls
                        )
                )
                self.grid.connect_cells(cell, direction)
            open_cells: list[Cell] = self.grid.get_open_cells()
            if open_cells:
                open_areas: list[Cell] = self.grid.get_open_areas(open_cells)
                if open_areas:
                    self.correct_open_areas(open_areas)

    def correct_open_areas(self, open_areas: list[Cell]) -> None:
        new_open_areas: list[Cell] = open_areas
        for center in open_areas:
            if center not in new_open_areas:
                continue
            direction = self.random_num_generator.choice(list(Wall))
            self.grid.disconnect_cells(center, direction)
            open_cells = self.grid.get_open_cells()
            if not open_cells:
                return
            new_open_areas = self.grid.get_open_areas(open_cells)
