"""Configuration file parsing and validation."""

import sys
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic import model_validator

MAX_SIZE: int = 200

DEFAULT_LOGO: list[str] = [
    "1010111",
    "1010001",
    "1110111",
    "0010100",
    "0010111"
]


class InternalConfig(BaseModel):
    """Settings that do not come from the configuration file.

    Attributes:
        logo: Rows of ``"0"``/``"1"`` drawing the "42"; ``"1"`` is a fully
            closed cell. An empty list disables the pattern.
    """

    logo: list[str] = DEFAULT_LOGO


class UserConfig(BaseModel):
    """Maze settings read from the configuration file.

    Attributes:
        width: Number of columns, 1 to ``MAX_SIZE``.
        height: Number of rows, 1 to ``MAX_SIZE``.
        entry: Entry ``(x, y)``, inside the maze.
        exit: Exit ``(x, y)``, inside the maze and different from entry.
        output_file: Path of the hexadecimal output file.
        perfect: ``True`` for a perfect maze, ``False`` for a braided one.
        seed: Seed for reproducible mazes, ``None`` for a random one.
    """

    model_config = ConfigDict(validate_assignment=True)
    width: int = Field(gt=0, le=MAX_SIZE)
    height: int = Field(gt=0, le=MAX_SIZE)
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str = Field(min_length=1)
    perfect: bool
    seed: int | None = None

    def check_entry_position(self) -> str | None:
        """Return an error message if the entry is outside the maze."""
        if (
            not 0 <= self.entry[0] < self.width
            or not 0 <= self.entry[1] < self.height
        ):
            return (
                f"ENTRY {self.entry} must be inside the maze "
                f"(0..{self.width - 1}, 0..{self.height - 1})"
            )
        return None

    def check_exit_position(self) -> str | None:
        """Return an error message if the exit is outside the maze."""
        if (
            not 0 <= self.exit[0] < self.width
            or not 0 <= self.exit[1] < self.height
        ):
            return (
                f"EXIT {self.exit} must be inside the maze "
                f"(0..{self.width - 1}, 0..{self.height - 1})"
            )
        return None

    def check_compare_entry_and_exit(self) -> str | None:
        """Return an error message if the entry and the exit are equal."""
        if self.entry == self.exit:
            return (
                f"ENTRY and EXIT must be different cells, both are "
                f"{self.entry}"
            )
        return None

    @model_validator(mode="after")
    def validate_model(self) -> "UserConfig":
        """Check the rules that involve several fields at once.

        Raises:
            ValueError: With every failed check, one per line.
        """
        checks: list[str | None] = [
            self.check_entry_position(),
            self.check_exit_position(),
            self.check_compare_entry_and_exit(),
        ]
        errors: list[str] = [check for check in checks if check is not None]
        if errors:
            raise ValueError("\n".join(errors))
        return self

    @field_validator("entry", "exit", mode="before")
    @classmethod
    def validate_coordinates(cls, value: Any) -> Any:
        """Split an ``"x,y"`` string into a pair for pydantic to convert.

        Raises:
            ValueError: If the string does not hold exactly two values.
        """
        if not isinstance(value, str):
            return value
        coordinates: list[str] = value.split(",")
        if len(coordinates) != 2:
            raise ValueError(f"{value} is wrong, expected x,y")
        return (coordinates[0].strip(), coordinates[1].strip())

    @field_validator("seed", mode="before")
    @classmethod
    def validate_seed(cls, value: Any) -> Any:
        """Accept the string ``"None"`` as "no seed"."""
        if value == "None":
            return None
        return value


def read_config(file: str) -> tuple[bool, str]:
    """Read the whole configuration file.

    Args:
        file: Path of the configuration file.

    Returns:
        ``(True, content)`` on success, ``(False, error message)`` if the
        file cannot be read. The error is also printed to stderr.
    """
    try:
        with open(file, "r", encoding="utf-8-sig") as fd:
            return (True, fd.read())
    except (OSError, UnicodeDecodeError) as error:
        print(f"Error: cannot read {file}: {error}", file=sys.stderr)
        return (False, f"{error}")


def config_to_dict(config: str) -> dict[str, str]:
    """Parse ``KEY=VALUE`` lines into a dict with lowercase keys.

    Blank lines and lines starting with ``#`` are ignored.

    Args:
        config: The configuration file content.

    Returns:
        The parsed keys and values, both stripped.

    Raises:
        ValueError: On a line that is not ``KEY=VALUE`` or a repeated key.
    """
    config_dict: dict[str, str] = {}
    for raw_line in config.splitlines():
        line: str = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        data: list[str] = [d.strip() for d in line.split("=")]
        if len(data) != 2 or not data[0] or not data[1]:
            raise ValueError(
                "Syntax error: In configuration file "
                f"at line -> {line}\n Expected syntax: Key=Value"
            )
        key: str = data[0].lower()
        if key in config_dict:
            raise ValueError(
                "Duplication error: "
                f"at line -> {line}\n Every line should appear only once"
            )
        config_dict[key] = data[1]
    return config_dict
