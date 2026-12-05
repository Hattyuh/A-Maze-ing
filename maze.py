from config_manager import UserConfig, InternalConfig
from pydantic import ValidationError
from typing import Any, TypeVar
from enum import IntFlag, Enum


ConfigT = TypeVar("ConfigT", UserConfig, InternalConfig)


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


class Maze:
    def __init__(
            self,
            user_config: UserConfig,
            internal_config: InternalConfig
    ) -> None:
        self.user_config = user_config
        self.internal_config = internal_config
        self.grid: list[list[Cell]] = self.create_grid()

    def _update_config(
            self,
            changes: dict[str, Any],
            config_mode: ConfigT
    ) -> ConfigT:
        config: dict[str, Any] = config_mode.model_dump()
        config.update(changes)
        config_mode = type(config_mode).model_validate(config)
        return config_mode

    def update_user_config(self, changes: dict[str, Any]) -> None:
        self.user_config = self._update_config(
            changes, self.user_config
        )

    def update_internal_config(self, changes: dict[str, Any]) -> None:
        self.internal_config = self._update_config(
            changes,
            self.internal_config
        )

    def show_config(self) -> None:
        config: dict[str, Any] = self.user_config.model_dump()
        print("Showing Maze Configs:")
        print("User Config:")
        for key, value in config.items():
            print(f"{key}: {value}")
        config = self.internal_config.model_dump()
        print("Internal Config:")
        for key, value in config.items():
            print(f"{key}: {value}")

    def create_grid(self) -> list[list[Cell]]:
        grid: list[list[Cell]] = []
        for height in range(self.user_config.height):
            row: list[Cell] = []
            for width in range(self.user_config.width):
                row.append(Cell((width, height)))
            grid.append(row)
        return grid

    def place_42_pattern(self) -> None:
        pass

    def generation_algorithm(self) -> None:
        pass

    def show_grid(self) -> None:
        for row in self.grid:
            for cell in row:
                print(f"{cell.pos}", end="")
            print()

    def generate_maze(self) -> None:
        self.grid = self.create_grid()
        self.place_42_pattern()
        self.generation_algorithm()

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
            not 0 <= coordinates[0] < self.user_config.width
            or not 0 <= coordinates[1] < self.user_config.height
        ):
            return None
        return self.grid[coordinates[1]][coordinates[0]]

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
