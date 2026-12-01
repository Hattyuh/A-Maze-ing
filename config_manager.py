from pydantic import BaseModel
import sys


class MazeConfig(BaseModel):
    config_file: str
    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str = "maze.txt"
    perfect: bool = False
    seed: int | None = None


# This gets configurations from the configuration file for use
def read_config(file: str) -> tuple[bool, str]:
    try:
        with open(file, "r") as fd:
            config: str = fd.read()
            return (True, config)
    except (OSError) as error:
        print(
            f"[STDERR] error read_config - {file} - {error}",
            file=sys.stderr
        )
        return (False, f"{error}")


def config_to_dict(config: str) -> dict[str, str]:
    pass


def validate_config(config: dict[str, str]) -> bool:
    pass


def config_to_string(config: dict[str, str]) -> str:
    pass


# This loads in the configurations by modifying the config file
def write_config(file: str, config: str) -> bool:
    try:
        with open(file, "w") as fd:
            fd.write(config)
            return True
    except (OSError) as error:
        print(
            f"[STDERR] error write_config - {file} - {error}",
            file=sys.stderr
        )
        return False
