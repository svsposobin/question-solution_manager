from pathlib import Path
from logging.config import fileConfig
from logging import getLogger, Logger
from typing import Optional

from src.constants import PROJECT_ROOT


class LoggerConf:  # Упрощенная реализация
    def __init__(self, logs_dir_path: Path, logs_dir_name: str = "logs", app_name: str = "app"):
        self._logs_dir: Path = logs_dir_path / Path(logs_dir_name)
        self._app_name: str = app_name
        self._logger: Optional[Logger] = self._setup()

    def _setup(self) -> Logger:
        self._logs_dir.mkdir(parents=True, exist_ok=True)

        config_path = PROJECT_ROOT / "logging.conf"

        fileConfig(
            fname=config_path,
            defaults={
                "log_dir": str(self._logs_dir),
                "app_name": str(self._app_name)
            },
            disable_existing_loggers=False
        )

        return getLogger("app")

    def info(self, message: str):
        if self._logger:
            self._logger.info(message)

        else:
            raise RuntimeError("Logger not initialized. Call setup() first.")

    def debug(self, message: str):
        if self._logger:
            self._logger.debug(message)

    def warning(self, message: str):
        if self._logger:
            self._logger.warning(message)

    def error(self, message: str):
        if self._logger:
            self._logger.error(message)

    def critical(self, message: str):
        if self._logger:
            self._logger.critical(message)
