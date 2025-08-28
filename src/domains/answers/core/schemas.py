from datetime import datetime
from string import punctuation as str_punctuation
from typing import Optional, Dict

from pydantic import Field, BaseModel, field_validator

from src.schemas import BaseValidationModel, BaseResponseModel


class Answer(BaseModel):
    id: int
    user_id: int
    text: str
    created_at: Optional[datetime] = None


class AddAnswerValidationModel(BaseValidationModel):
    question_id: int = Field(ge=1)
    user_id: int = Field(ge=1)
    text: str = Field(
        min_length=1,
        max_length=500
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


class GetAnswerByIdValidationModel(BaseValidationModel):
    answer_id: int = Field(ge=1)


class DeleteAnswerByIdValidationModel(BaseValidationModel):
    answer_id: int = Field(ge=1)


class AddAnswerResponseModel(BaseResponseModel):
    detail: Optional[Dict[str, str]] = None


class GetAnswerByIDResponseModel(BaseResponseModel):
    detail: Optional[Answer] = None


class DeleteAnswerByIDResponseModel(BaseResponseModel):
    detail: Optional[str] = None
