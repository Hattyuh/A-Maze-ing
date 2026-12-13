from sys import argv, exit
from pydantic import ValidationError
from mazegen import config_manager
from mazegen.maze import Maze
from maze_visualizer import MazeVisualizer


def main(args: list[str]) -> int:
    if len(args) != 2:
        print("Usage a_maze_ing.py <file>")
        return 1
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
        maze = Maze(
            config,
            config_manager.InternalConfig.model_validate(
                {"config_file": file_name}
            )
        )
    except ValidationError as error:
        for e in error.errors():
            if e["loc"]:
                print(f"{e['loc'][0]} error: ")
            print(f"{e['msg'].removeprefix('Value error, ')}")
        return 4
    maze.generate_maze()
    maze.solve_maze()
    v = MazeVisualizer(maze)
    v.run()
    return 0


if __name__ == "__main__":
    exit(main(argv))
