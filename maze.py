from config_manager import UserConfig, InternalConfig
from maze_grid import Grid
from maze_generator import MazeGenerator
from maze_solver import MazeSolver
from typing import Any, TypeVar
import sys


ConfigT = TypeVar("ConfigT", UserConfig, InternalConfig)


class Maze:
    def __init__(
            self,
            user_config: UserConfig,
            internal_config: InternalConfig
    ) -> None:
        self.user_config = user_config
        self.internal_config = internal_config
        # self.grid, self.generator, self.solver comes from here
        self.update_maze()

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
            changes, self.internal_config
        )

    def _update_grid(self) -> None:
        self.grid = Grid(
            self.user_config.width,
            self.user_config.height
        )

    def _update_generator(self) -> None:
        self.generator = MazeGenerator(
            self.grid,
            self.user_config.seed
        )

    def _update_solver(self) -> None:
        self.solver = MazeSolver(
            self.grid
        )

    def update_maze(self) -> None:
        self._update_grid()
        self.grid.setup_grid(
            self.internal_config.logo,
            self.user_config.entry,
            self.user_config.exit
        )
        self._update_generator()
        self._update_solver()

    def generate_maze(self) -> None:
        if self.user_config.perfect:
            self.generator.generate_perfect(self.user_config.entry)
        else:
            self.generator.generate_non_perfect(self.user_config.entry)

    def solve_maze(self) -> None:
        self.solver.solve(self.user_config.entry)

    def _build_output(self) -> str:
        output: str = ""
        for row in self.grid.cells:
            for cell in row:
                output += f"{cell.walls:X}"
            output += "\n"
        output += "\n"
        output += f"{self.user_config.entry[0]}"
        output += ","
        output += f"{self.user_config.entry[1]}"
        output += "\n"
        output += f"{self.user_config.exit[0]}"
        output += ","
        output += f"{self.user_config.exit[1]}"
        output += "\n"
        output += f"{self.solver.solution_directions}"
        output += "\n"
        return output

    def write_output_file(self) -> bool:
        try:
            with open(self.user_config.output_file, "w") as fd:
                fd.write(self._build_output())
                return True
        except (OSError) as error:
            print(
                f"[STDERR] error write_output_file - {error}",
                file=sys.stderr
            )
            return False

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

    def show_grid(self) -> None:
        for row in self.grid.cells:
            for cell in row:
                if cell.entry:
                    c: str = "E"
                elif cell.exit:
                    c = "X"
                elif cell.blocked:
                    c = "#"
                else:
                    c = "o"
                print(f"{c}", end="")
            print()

    def show_walls(self) -> None:
        for row in self.grid.cells:
            for cell in row:
                print(f"{cell.walls:X}", end="")
            print()
