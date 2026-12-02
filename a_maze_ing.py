from sys import argv, exit
import config_manager
from pydantic import ValidationError, model_validate

if __name__ == "__main__":
    if len(argv) != 2:
        print("Usage a_maze_ing.py <file>")
        exit(1)
    # save file name
    file_name: str = argv[1]
    result: tuple[bool, str] = config_manager.read_config(file_name)
    if result[0]:
        try:
            data: dict[str, str] = config_manager.config_to_dict(result[1])
            data.update({"config_file": file_name})
        except ValueError as error:
            print(str(error).removeprefix("Value error, "))
    else:
        exit(2)
    try:
        config = config_manager.MazeConfig.model_validate(data)
    except ValidationError as error:
        for e in error.errors():
            if e["loc"]:
                print(f"{e["loc"][0]} error: ")
            print(f"{e["msg"].removeprefix("Value error, ")}")
        exit(3)
