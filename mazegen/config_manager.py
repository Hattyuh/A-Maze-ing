from pydantic import (
    BaseModel,
    Field,
    model_validator,
    field_validator,
    FilePath,
    ConfigDict
)
import sys
from typing import Self, Any


class InternalConfig(BaseModel):
    config_file: FilePath
    logo: list[str] = [
        "1010111",
        "1010001",
        "1110111",
        "0010100",
        "0010111"
    ]
    logo_color: str = "black"
    wall_color: str = "white"
    base_color: str = "grey"


class UserConfig(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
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
    def validate_coordinates(cls, value: Any) -> Any:
        if not isinstance(value, str):
            return value
        coordinates: list[str] = value.split(",", 1)
        if len(coordinates) != 2 or "," in coordinates[1]:
            raise ValueError(f"{value} is wrong")
        return (coordinates[0], coordinates[1])

    @field_validator("seed", mode="before")
    @classmethod
    def validate_seed(cls, value: Any) -> Any:
        if value == "None":
            return None
        return value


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


def config_to_string(config: UserConfig) -> str:
    config_dict: dict[str, Any] = config.model_dump()
    config_string: str = ""
    for key, value in config_dict.items():
        if isinstance(value, tuple):
            setting: str = str(value[0]) + "," + str(value[1])
        else:
            setting = str(value)
        config_string += key + "=" + setting + "\n"
    return config_string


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
