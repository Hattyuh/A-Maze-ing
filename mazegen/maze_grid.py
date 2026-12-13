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
        self.entry: bool = False
        self.exit: bool = False

    def is_wall_up(self, wall: Wall) -> bool:
        return bool(self.walls & wall)

    def is_available(self) -> bool:
        return (not self.blocked and not self.visited)

    def is_dead_end(self) -> bool:
        return self.walls.bit_count() == 3

    def remove_wall(self, wall: Wall) -> None:
        self.walls &= (~ wall)

    def add_wall(self, wall: Wall) -> None:
        self.walls = self.walls | wall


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
                row.append(Cell((x, y)))
            grid.append(row)
        return grid

    def _set_entry_point(self, entry_point: tuple[int, int]) -> None:
        self.cells[entry_point[1]][entry_point[0]].entry = True

    def _set_exit_point(self, exit_point: tuple[int, int]) -> None:
        self.cells[exit_point[1]][exit_point[0]].exit = True

    def _find_logo_position(
            self,
            logo: list[str],
            logo_width: int,
            logo_height: int
    ) -> tuple[int, int] | None:
        center: tuple[int, int] = (
            (self.width - logo_width) // 2,
            (self.height - logo_height) // 2
        )
        if self._can_place_logo(logo, center[0], center[1]):
            return center
        best_position: tuple[int, int] | None = None
        best_distance: float = float("inf")
        for y in range(1, self.height - logo_height):
            for x in range(1, self.width - logo_width):
                if self._can_place_logo(logo, x, y):
                    distance: int = abs(center[0] - x) + abs(center[1] - y)
                    if distance < best_distance:
                        best_position = (x, y)
                        best_distance = distance
        return best_position

    def _can_place_logo(
        self,
        logo: list[str],
        start_x: int,
        start_y: int
    ) -> bool:
        logo_width: int = len(logo[0])
        logo_height: int = len(logo)
        for y in range(logo_height):
            for x in range(logo_width):
                cell: Cell = self.cells[start_y + y][start_x + x]
                if (
                    logo[y][x] == "1"
                    and (cell.entry or cell.exit)
                ):
                    return False
        return True

    def _set_logo(self, logo: list[str]) -> None:
        logo_width: int = len(logo[0])
        logo_height: int = len(logo)
        if (
            not logo_height <= self.height - 2
            or not logo_width <= self.width - 2
        ):
            print("There is no space for the logo")
            return
        logo_pos: tuple[int, int] | None = self._find_logo_position(
            logo, logo_width, logo_height
        )
        if not logo_pos:
            raise ValueError("There is no possible logo position")
        start_x, start_y = logo_pos
        for y in range(logo_height):
            for x in range(logo_width):
                cell: Cell = self.cells[start_y + y][start_x + x]
                cell.blocked = logo[y][x] == "1"

    def setup_grid(
        self,
        logo: list[str],
        entry_point: tuple[int, int],
        exit_point: tuple[int, int]
    ) -> None:
        self._set_entry_point(entry_point)
        self._set_exit_point(exit_point)
        self._set_logo(logo)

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

    def disconnect_cells(self, cell: Cell, direction: Wall) -> None:
        neighbor: Cell | None = self.get_cell_neighbor(cell, direction)
        if (
            neighbor is not None
            and not neighbor.blocked
            and not cell.blocked
        ):
            cell.add_wall(direction)
            neighbor.add_wall(WALL_PAIRS[direction])

    def get_dead_ends(self) -> list[Cell]:
        dead_ends: list[Cell] = []
        for row in self.cells:
            for cell in row:
                if cell.is_dead_end():
                    dead_ends.append(cell)
        return dead_ends

    def get_removable_walls(self, cell: Cell) -> list[Wall]:
        removable_walls: list[Wall] = []
        if cell.blocked:
            return removable_walls
        for direction in Wall:
            if cell.is_wall_up(direction):
                neighbor: Cell | None = self.get_cell_neighbor(cell, direction)
                if neighbor is not None and not neighbor.blocked:
                    removable_walls.append(direction)
        return removable_walls

    def get_open_cells(self) -> list[Cell]:
        open_cells: list[Cell] = []
        for row in self.cells:
            for cell in row:
                if cell.walls == 0:
                    open_cells.append(cell)
        return open_cells

    def get_open_areas(self, open_cells: list[Cell]) -> list[Cell]:
        open_areas: list[Cell] = []
        for cell in open_cells:
            wall_count: int = 0
            for direction in Wall:
                neighbor: Cell | None = self.get_cell_neighbor(cell, direction)
                if neighbor is not None:
                    for dir in Wall:
                        if dir != direction and dir != WALL_PAIRS[direction]:
                            if neighbor.is_wall_up(dir):
                                wall_count += 1
            if wall_count == 0:
                open_areas.append(cell)
        return open_areas

    def create_open_area(self, cell: Cell) -> None:
        for direction in Wall:
            neighbor: Cell | None = self.get_cell_neighbor(cell, direction)
            if neighbor is not None:
                for dir in Wall:
                    self.connect_cells(neighbor, dir)

    def get_reachable_neighbors(self, cell: Cell) -> list[tuple[Wall, Cell]]:
        reachable_neighbors: list[tuple[Wall, Cell]] = []
        for direction in Wall:
            if not cell.is_wall_up(direction):
                neighbor: Cell | None = self.get_cell_neighbor(cell, direction)
                if (
                    neighbor is not None
                    and not neighbor.is_wall_up(WALL_PAIRS[direction])
                ):
                    reachable_neighbors.append((direction, neighbor))
        return reachable_neighbors
