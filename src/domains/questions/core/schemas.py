from datetime import datetime
from typing import Optional, List, Dict
from string import punctuation as str_punctuation

from pydantic import Field, BaseModel, field_validator

from src.domains.answers.core.schemas import Answer
from src.schemas import BaseValidationModel, BaseResponseModel


class Question(BaseModel):
    id: int
    text: str
    created_at: datetime


class QuestionAnswersResponseModel(BaseModel):
    question: Optional[Question] = None
    answers: Optional[List[Answer]] = []


class GetQuestionsValidationModel(BaseValidationModel):
    page: int = Field(ge=1)


class CreateQuestionValidationModel(BaseValidationModel):  # Упрощенная валидация
    text: str = Field(
        min_length=2,
        max_length=100,
    )

    @field_validator("text", mode="after")  # noqa
    @classmethod
    def text_validator(cls, value: str) -> str:
        if all(char == '"' for char in value):
            raise ValueError("Строка не может состоять только из ковычек")

        if len(value) == 1:
            if value in str_punctuation or value.isspace():
                raise ValueError("Строка не может состоять из одного спецсимвола")

        return value.strip()


class GetAllAnswersValidationModel(BaseValidationModel):
    id: int = Field(ge=1)


class DeleteQuestionValidationModel(BaseValidationModel):
    id: int = Field(ge=1)


class GetQuestionsResponseModel(BaseResponseModel):
    detail: Optional[List[Question]] = []


class CreateQuestionResponseModel(BaseResponseModel):
    detail: Optional[Question] = None


class GetAllAnswersForQuestionResponseModel(BaseResponseModel):
    detail: Optional[QuestionAnswersResponseModel | str] = None


class DeleteQuestionResponseModel(BaseResponseModel):
    detail: Optional[Dict[str, str]] = None
