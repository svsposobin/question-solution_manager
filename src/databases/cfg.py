from os import getenv as os_getenv
from typing import Optional

from dotenv import load_dotenv, find_dotenv

from src.databases.dto import DBEnvironmentsDTO
from src.databases.interface import DBConfigInterface

load_dotenv(find_dotenv(".env.test"))


class Database(DBConfigInterface):
    def __init__(
            self,
            db: DBEnvironmentsDTO,
            dsn_db_name: str,
            dsn_driver: str
    ) -> None:
        self._HOST: str = db.HOST
        self._PORT: str = db.PORT
        self._USER: str = db.USER
        self._PASSWORD: Optional[str] = db.PASSWORD
        self._DATABASE: str = db.DATABASE
        self._DSN_DATABASE: str = dsn_db_name
        self._DSN_DRIVER: str = dsn_driver

        self.DSN: str = self._generate_dsn()

    def _generate_dsn(self) -> str:
        return f"{self._DSN_DATABASE}+{self._DSN_DRIVER}://{
            self._USER}:{self._PASSWORD}@{self._HOST}:{self._PORT}/{self._DATABASE}"


database: Database = Database(
    db=DBEnvironmentsDTO(
        HOST=os_getenv("DB_HOST", ""),
        PORT=os_getenv("DB_PORT", ""),
        USER=os_getenv("DB_USER", ""),
        PASSWORD=os_getenv("DB_PASSWORD", ""),
        DATABASE=os_getenv("DB_NAME", "")
    ),
    dsn_db_name=os_getenv("DSN_DB_NAME", ""),
    dsn_driver=os_getenv("DSN_DRIVER", "")
)
