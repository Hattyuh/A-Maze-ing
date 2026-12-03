from config_manager import UserConfig, InternalConfig
from pydantic import ValidationError
from typing import Any, TypeVar


ConfigT = TypeVar("ConfigT", UserConfig, InternalConfig)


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


class Cell:
    def __init__(self, pos: tuple[int, int]) -> None:
        self.pos: tuple[int, int] = pos
        self.walls: int = 0b1111
        self.visited: bool = False
        self.blocked: bool = False
