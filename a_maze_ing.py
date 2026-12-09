from sys import argv, exit
import config_manager
from pydantic import ValidationError
from maze import Maze
# from maze_visualizer import MazeVisualizer
from typing import Any


# def test_visualizer(maze: Maze) -> None:
#    v = MazeVisualizer(maze)
#    v.run()


def test_output_file(maze: Maze) -> None:
    maze.write_output_file()


def test_solve(maze: Maze) -> None:
    for cell in maze.solver.solution_path:
        print(cell.walls, cell.pos)
    print("Solution:", maze.solver.solution_directions)
    maze.solve_maze()
    for cell in maze.solver.solution_path:
        print(cell.walls, cell.pos)
    print("Solution:", maze.solver.solution_directions)


def test_open_areas(maze: Maze) -> None:
    print(maze.grid is maze.generator.grid)
    if maze.grid.get_open_cells():
        for cell in maze.grid.get_open_cells():
            print("Open cell:", cell.pos)
            # create open area
            maze.grid.create_open_area(cell)
    else:
        print("There are no open cells")
    maze.show_walls()
    if maze.grid.get_open_areas(maze.grid.get_open_cells()):
        for cell in maze.grid.get_open_areas(maze.grid.get_open_cells()):
            print("Open area:", cell.pos)
    else:
        print("There are no open areas")
    for cell in maze.grid.get_open_cells():
        print("Open cell:", cell.pos)
    maze.generator.correct_open_areas(
        maze.grid.get_open_areas(maze.grid.get_open_cells())
    )
    maze.show_walls()
    if maze.grid.get_open_areas(maze.grid.get_open_cells()):
        for cell in maze.grid.get_open_areas(maze.grid.get_open_cells()):
            print("Open area:", cell.pos)
    else:
        print("There are no open areas")
    print(maze.grid is maze.generator.grid)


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
    print("\nMaze Walls:")
    new_maze.generate_maze()
    new_maze.show_walls()
    # test_open_areas(new_maze)
    try:
        changes: dict[str, Any] = {
            "width": 20,
            "height": 20,
            "exit": (2, 5),
            "entry": (0, 0),
            "seed": 1,
            "perfect": False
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
    print("Maze is updated")
    new_maze.update_maze()
    print("\nMaze Walls:")
    new_maze.generate_maze()
    new_maze.show_walls()
    test_solve(new_maze)
    test_output_file(new_maze)
    # config_manager.write_config(
    #    file_name,
    #    config_manager.config_to_string(new_maze.user_config)
    # )
    # test_visualizer(new_maze)
    return 0


if __name__ == "__main__":
    exit(main(argv))
