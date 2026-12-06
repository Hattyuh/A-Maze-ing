from enum import IntFlag

class Wall(IntFlag):
    NORTH = 0b0001
    EAST = 0b0010
    SOUTH = 0b0100
    WEST = 0b1000


WALL_PAIRS: dict[Wall, Wall] = {
    Wall.NORTH: Wall.SOUTH,
    Wall.EAST: Wall.WEST,
    Wall.SOUTH: Wall.NORTH,
    Wall.WEST: Wall.EAST
}


class Cell:
    def __init__(self, pos: tuple[int, int]) -> None:
        self.pos: tuple[int, int] = pos
        self.walls: int = 0b1111
        self.visited: bool = False
        self.blocked: bool = False

    def is_wall_up(self, wall: Wall) -> bool:
        return bool(self.walls & wall)

    def is_available(self) -> bool:
        return (not self.blocked and not self.visited)

    def remove_wall(self, wall: Wall) -> None:
        self.walls &= (~ wall)

    def add_wall(self, wall: Wall) -> None:
        self.walls |= wall


class Grid:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.cells: list[list[Cell]] = self.create_grid()

    def create_grid(self) -> list[list[Cell]]:
        grid: list[list[Cell]] = []
        for y in range(self.height):
            row: list[Cell] = []
            for x in range(self.width):
                row.append(Cell((y, x)))
            grid.append(row)
        return grid

    def get_cell_neighbor(self, cell: Cell, direction: Wall) -> Cell | None:
        if not isinstance(direction, Wall):
            return None
        if direction == Wall.NORTH:
            coordinates: tuple[int, int] = (cell.pos[0], cell.pos[1] - 1)
        elif direction == Wall.EAST:
            coordinates = (cell.pos[0] + 1, cell.pos[1])
        elif direction == Wall.SOUTH:
            coordinates = (cell.pos[0], cell.pos[1] + 1)
        elif direction == Wall.WEST:
            coordinates = (cell.pos[0] - 1, cell.pos[1])
        else:
            return None
        if (
            not 0 <= coordinates[0] < self.width
            or not 0 <= coordinates[1] < self.height
        ):
            return None
        return self.cells[coordinates[1]][coordinates[0]]

    def get_available_neighbors(self, cell: Cell) -> list[tuple[Wall, Cell]]:
        available_neighbors: list[tuple[Wall, Cell]] = []
        for direction in Wall:
            neighbor: Cell | None = self.get_cell_neighbor(cell, direction)
            if neighbor is not None and neighbor.is_available():
                available_neighbors.append((direction, neighbor))
        return available_neighbors

    def connect_cells(self, cell: Cell, direction: Wall) -> None:
        neighbor: Cell | None = self.get_cell_neighbor(cell, direction)
        if (
            neighbor is not None
            and not neighbor.blocked
            and not cell.blocked
        ):
            cell.remove_wall(direction)
            neighbor.remove_wall(WALL_PAIRS[direction])
