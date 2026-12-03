from config_manager import UserConfig, InternalConfig
from pydantic import ValidationError
from typing import Any, TypeVar


ConfigT = TypeVar("ConfigT", UserConfig, InternalConfig)


class Maze:
    def __init__(
            self,
            user_config: UserConfig,
            internal_config: InternalConfig
    ) -> None:
        self.user_config = user_config
        self.internal_config = internal_config

    def _update_config(
            self,
            changes: dict[str, Any],
            config_mode: ConfigT
    ) -> ConfigT | None:
        config: dict[str, Any] = config_mode.model_dump()
        try:
            config.update(changes)
            config_mode = type(config_mode).model_validate(config)
            return config_mode
        except ValidationError:
            return None

    def update_user_config(self, changes: dict[str, Any]) -> bool:
        config: UserConfig | None = self._update_config(
            changes, self.user_config
        )
        if config is not None:
            self.user_config = config
            return True
        return False

    def update_internal_config(self, changes: dict[str, Any]) -> bool:
        config: InternalConfig | None = self._update_config(
            changes,
            self.internal_config
        )
        if config is not None:
            self.internal_config = config
            return True
        return False

    class Cell:
        def __init__(self) -> None:
            pass
