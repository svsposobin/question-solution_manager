from typing import Optional, Any

from pydantic import BaseModel, field_validator


class BaseValidationModel(BaseModel):
    pass

    @field_validator("*", mode="before")  # noqa
    @classmethod
    def empty_validator(cls, value: Optional[Any]) -> Optional[Any]:
        if value is not None and not str(value).strip():
            return None

        return value


class BaseErrorDetail(BaseModel):
    detail: Optional[str] = None
    status_code: Optional[int] = None


class BaseResponseModel(BaseModel):
    error: Optional[BaseErrorDetail] = None
