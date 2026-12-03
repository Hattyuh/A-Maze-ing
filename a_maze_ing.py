from sys import argv, exit
import config_manager
from pydantic import ValidationError


def show_file_show_config(
        file: str,
        config: config_manager.UserConfig
) -> None:
    print("File content: \n", config_manager.read_config(file))
    print("Config content: \n", config.model_dump())


def change_config(
        config: config_manager.UserConfig
) -> config_manager.UserConfig:
    config.width = 10
    return config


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
    except ValidationError as error:
        for e in error.errors():
            if e["loc"]:
                print(f"{e["loc"][0]} error: ")
            print(f"{e["msg"].removeprefix("Value error, ")}")
            return 4
    show_file_show_config(file_name, config)
    try:
        change_config(config)
    except ValidationError as error:
        for e in error.errors():
            if e["loc"]:
                print(f"{e["loc"][0]} error: ")
            print(f"{e["msg"].removeprefix("Value error, ")}")
            return 5
    config_manager.write_config(
        file_name,
        config_manager.config_to_string(config)
    )
    show_file_show_config(file_name, config)
    return 0


if __name__ == "__main__":
    exit(main(argv))
