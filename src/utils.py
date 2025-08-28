from typing import Generator

from fastapi import Request

from src.logger import LoggerConf


def get_logger(request: Request) -> Generator[LoggerConf, None, None]:
    """Позволяет обращаться к 'логгеру' через цепочку зависимость в цепочке, начиная с 'роута'!"""
    yield request.app.state.logger
