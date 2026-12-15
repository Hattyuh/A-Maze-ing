"""High-level maze: configuration, generation, solving and output file."""

import sys
from typing import Any

from .config_manager import InternalConfig, UserConfig
from .maze_generator import MazeGenerator
from .maze_grid import Grid
from .maze_solver import MazeSolver


class Maze:
    """A generated and solved maze built from a ``UserConfig``.

    Attributes:
        user_config: Size, entry, exit, output file, mode and seed.
        internal_config: Settings not read from the file (the "42" logo).
        grid: The carved grid, rebuilt by ``update_maze``.
        generator: The generator that carved ``grid``.
        solver: The solver holding the shortest path of ``grid``.
    """

    def __init__(
            self,
            user_config: UserConfig,
            internal_config: InternalConfig | None = None
    ) -> None:
        """Generate and solve a maze from the given configuration.

        Args:
            user_config: The validated maze settings.
            internal_config: Extra settings; defaults to the "42" logo.
        """
        self.user_config = user_config
        self.internal_config = internal_config or InternalConfig()
        self.update_maze()

    def update_user_config(self, changes: dict[str, Any]) -> None:
        """Replace some settings, validating the result.

        Call ``update_maze`` afterwards to apply them.

        Args:
            changes: Field names and their new values.

        Raises:
            pydantic.ValidationError: If the new settings are invalid.
        """
        config: dict[str, Any] = self.user_config.model_dump()
        config.update(changes)
        self.user_config = UserConfig.model_validate(config)

    def update_maze(self) -> None:
        """Build a new grid, then generate and solve it."""
        self.grid = Grid(self.user_config.width, self.user_config.height)
        self.grid.setup_grid(
            self.internal_config.logo,
            self.user_config.entry,
            self.user_config.exit,
            keep_centre_open=not self.user_config.perfect
        )
        self.generator = MazeGenerator(self.grid, self.user_config.seed)
        self.solver = MazeSolver(self.grid)
        self.generate_maze()
        self.solve_maze()

    def generate_maze(self) -> None:
        """Carve the grid in the mode chosen by ``user_config.perfect``."""
        if self.user_config.perfect:
            self.generator.generate_perfect(self.user_config.entry)
        else:
            self.generator.generate_non_perfect(self.user_config.entry)

    def solve_maze(self) -> None:
        """Compute a shortest path from the entry to the exit."""
        self.solver.solve(self.user_config.entry)

    def to_hex(self) -> str:
        """Return the maze in the output file format.

        One hexadecimal digit per cell, one row per line, then an empty
        line, the entry, the exit and the shortest path.
        """
        lines: list[str] = [
            "".join(f"{cell.walls:X}" for cell in row)
            for row in self.grid.cells
        ]
        entry_x, entry_y = self.user_config.entry
        exit_x, exit_y = self.user_config.exit
        lines += [
            "",
            f"{entry_x},{entry_y}",
            f"{exit_x},{exit_y}",
            self.solver.solution_directions,
        ]
        return "\n".join(lines) + "\n"

    def write_output_file(self) -> bool:
        """Write ``to_hex()`` to ``user_config.output_file``.

        Returns:
            ``True`` on success, ``False`` if the file cannot be written
            (the error is printed to stderr).
        """
        try:
            with open(self.user_config.output_file, "w") as fd:
                fd.write(self.to_hex())
            return True
        except OSError as error:
            print(
                f"Error: cannot write {self.user_config.output_file}: "
                f"{error}",
                file=sys.stderr
            )
            return False
