"""A-Maze-ing: generate a maze from a config file, save it and show it.

Usage::

    python3 a_maze_ing.py config.txt
"""

import os
import sys

from pydantic import ValidationError

from mazegen import config_manager
from mazegen.maze import Maze
from maze_visualizer import MazeVisualizer


def print_validation_errors(error: ValidationError) -> None:
    """Print each pydantic error as a short, readable message.

    A field error is prefixed with its key, e.g. ``WIDTH: ...``; for a
    coordinate the index is added, e.g. ``ENTRY[1]`` for the y value.
    """
    for detail in error.errors():
        message: str = detail["msg"].removeprefix("Value error, ")
        location: tuple[int | str, ...] = detail["loc"]
        if not location:
            print(f"Config error: {message}", file=sys.stderr)
            continue
        key: str = str(location[0]).upper()
        if len(location) > 1:
            key += f"[{location[1]}]"
        print(f"{key}: {message}", file=sys.stderr)


def is_same_file(first: str, second: str) -> bool:
    """Return whether both paths exist and point to the same file."""
    try:
        return os.path.samefile(first, second)
    except OSError:
        return False


def main(args: list[str]) -> int:
    """Run the program.

    Args:
        args: The command line, ``[program, config_file]``.

    Returns:
        The exit status: 0 on success, non-zero on any error.
    """
    if len(args) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>", file=sys.stderr)
        return 1
    file_name: str = args[1]
    read_ok, content = config_manager.read_config(file_name)
    if not read_ok:
        return 2
    try:
        data: dict[str, str] = config_manager.config_to_dict(content)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 3
    try:
        config = config_manager.UserConfig.model_validate(data)
    except ValidationError as error:
        print_validation_errors(error)
        return 4
    if is_same_file(config.output_file, file_name):
        print(
            "OUTPUT_FILE: must not be the configuration file itself",
            file=sys.stderr
        )
        return 4
    maze = Maze(config)
    if not maze.write_output_file():
        return 5
    try:
        MazeVisualizer(maze).run()
    except RuntimeError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 6
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except KeyboardInterrupt:
        sys.exit(130)
