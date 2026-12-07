from sys import argv, exit
import config_manager
from pydantic import ValidationError
from maze import Maze
from typing import Any


def main(args: list[str]) -> int:
    if len(args) != 2:
        print("Usage a_maze_ing.py <file>")
        return 1
    # save file name
    file_name: str = args[1]
    result: tuple[bool, str] = config_manager.read_config(file_name)
    if result[0]:
        try:
            data: dict[str, str] = config_manager.config_to_dict(result[1])
        except ValueError as error:
            print(str(error).removeprefix("Value error, "))
            return 3
    else:
        return 2
    try:
        config = config_manager.UserConfig.model_validate(data)
        new_maze = Maze(
            config,
            config_manager.InternalConfig.model_validate(
                {"config_file": file_name}
            )
        )
    except ValidationError as error:
        for e in error.errors():
            if e["loc"]:
                print(f"{e["loc"][0]} error: ")
            print(f"{e["msg"].removeprefix("Value error, ")}")
        return 4
    # Test
    # new_maze.show_config()
    try:
        changes: dict[str, Any] = {
            "width": 11,
            "height": 9,
            "exit": (3, 2),
            "entry": (2, 2),
            "seed": 2
        }
        new_maze.update_user_config(changes)
    except ValidationError as error:
        for e in error.errors():
            if e["loc"]:
                print(f"{e["loc"][0]} error: ")
            print(f"{e["msg"].removeprefix("Value error, ")}")
        return 5
    print()
    # new_maze.show_config()
    print("\nMaze Grid:")
    new_maze.show_grid()
    new_maze.show_walls()
    try:
        new_maze.update_maze()
        new_maze.generate_maze()
    except ValueError as error:
        print(error)
    print("\nMaze Grid:")
    new_maze.show_grid()
    new_maze.show_walls()
    config_manager.write_config(
        file_name,
        config_manager.config_to_string(new_maze.user_config)
    )
    return 0


if __name__ == "__main__":
    exit(main(argv))
