from abc import ABC, abstractmethod

from src.databases.dto import DBEnvironmentsDTO


class DBConfigInterface(ABC):
    @abstractmethod
    def __init__(self, database: DBEnvironmentsDTO, dsn_db_name: str, dsn_driver: str) -> None:  # noqa
        raise NotImplementedError()

    @abstractmethod
    def _generate_dsn(self) -> str:
        raise NotImplementedError()
