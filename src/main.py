from sys import path as sys_path
from os import getcwd as os_getcwd

from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

# Adding ./src to python path for running from console purpose:
sys_path.append(os_getcwd())

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from uvicorn import run as uvicorn_run

from src.lifespan import lifespan
from src.constants import API_DOC_METADATA
from src.handlers import single_exception_handler
from src.domains.questions.versions.v1.routes import router as questions_router
from src.domains.answers.versions.v1.routes import router as answers_router

# Необходимо для корректной работы алхимии с разбитыми моделями по доменам
from src.domains.questions.core.models import Questions  # noqa
from src.domains.answers.core.models import Answers  # noqa
from src.domains.users.core.models import Users  # noqa

app: FastAPI = FastAPI(
    lifespan=lifespan,
    title=API_DOC_METADATA["title"],
    description=API_DOC_METADATA["description"],
    version=API_DOC_METADATA["version"]
)

# Единый обработчик ошибок, можно разбить
app.add_exception_handler(Exception, single_exception_handler)
app.add_exception_handler(ValidationError, single_exception_handler)
app.add_exception_handler(SQLAlchemyError, single_exception_handler)
app.add_exception_handler(RequestValidationError, single_exception_handler)
app.add_exception_handler(HTTPException, single_exception_handler)

app.add_middleware(
    CORSMiddleware,  # type: ignore
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        # Либо добавьте свой тестовый домен
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(questions_router)
app.include_router(answers_router)

if __name__ == "__main__":
    uvicorn_run(app=app, host="0.0.0.0", port=8000)
