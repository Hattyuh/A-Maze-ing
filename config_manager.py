from pydantic import BaseModel, Field, model_validator, field_validator
import sys
from typing import Self


class MazeConfig(BaseModel):
    config_file: str
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str = "maze.txt"
    perfect: bool = False
    seed: int | None = None

    def check_entry_position(self) -> str | None:
        if (
            (not 0 <= self.entry[0] < self.width)
            or
            (not 0 <= self.entry[1] < self.height)
        ):
            return (
                f"\nMaze Entry error: {self.entry} - "
                f"Entry must be inside the maze ({self.width},{self.height})"
            )
        return None

    def check_exit_position(self) -> str | None:
        if (
            (not 0 <= self.exit[0] < self.width)
            or
            (not 0 <= self.exit[1] < self.height)
        ):
            return (
                f"\nMaze Exit error: {self.exit} - "
                f"Exit must be inside the maze ({self.width},{self.height})"
            )
        return None

    def check_compare_entry_and_exit(self) -> str | None:
        if self.entry == self.exit:
            return (
                f"\nMaze Entry-Exit error: {self.entry}-{self.exit} - "
                "The entry and the exit must be different"
            )
        return None

    @model_validator(mode="after")
    def validate_model(self) -> Self:
        checks: list[str | None] = [
            self.check_entry_position(),
            self.check_exit_position(),
            self.check_compare_entry_and_exit(),
        ]
        errors: list[str] = [check for check in checks if check is not None]
        if errors:
            raise ValueError(";".join(errors) + "\n")
        return self

    @field_validator("entry", "exit", mode="before")
    @classmethod
    def validate_coordinates(cls, value: str) -> tuple[int, int]:
        coordinates: list[str] = value.split(",", 1)
        if len(coordinates) != 2 or "," in coordinates[1]:
            raise ValueError(f"{value} is wrong")
        return (int(coordinates[0]), int(coordinates[1]))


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
    config_dict: dict[str, str] = {}
    lines: list[str] = [line.strip() for line in config.splitlines()]
    for line in lines:
        if not line or line.startswith("#"):
            continue
        data: list[str] = [d.strip() for d in line.split("=")]
        data[0] = data[0].lower()
        if len(data) != 2 or not data[0] or not data[1]:
            raise ValueError(
                "Syntax error: In configuration file "
                f"at line -> {line}\n Expected syntax: Key=Value"
            )
        if data[0] in config_dict:
            raise ValueError(
                "Duplication error: "
                f"at line -> {line}\n Every line should appear only once"
            )
        config_dict.update({data[0]: data[1]})
    return config_dict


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
