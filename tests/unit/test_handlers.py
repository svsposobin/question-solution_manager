import pytest

from json import loads as json_loads
from unittest.mock import MagicMock

from fastapi import Request, HTTPException, status
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy.exc import SQLAlchemyError

from src.handlers import single_exception_handler
from src.logger import LoggerConf


@pytest.mark.asyncio
class TestSingleExceptionHandler:

    @staticmethod
    async def test_validation_error_handling():
        mock_request = MagicMock(spec=Request)
        mock_logger = MagicMock(spec=LoggerConf)
        mock_request.app.state.logger = mock_logger

        class TestModel(BaseModel):
            value: int = Field(gt=0)

        try:
            TestModel(value=-1)
        except ValidationError as e:
            validation_error = e

        response = await single_exception_handler(mock_request, validation_error)  # noqa

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        response_data = json_loads(response.body.decode('utf-8'))  # type: ignore
        assert response_data['error'] == 'Ошибка валидации'
        assert 'details' in response_data
        mock_logger.error.assert_called_once()

    @staticmethod
    async def test_request_validation_error_handling():
        mock_request = MagicMock(spec=Request)
        mock_logger = MagicMock(spec=LoggerConf)
        mock_request.app.state.logger = mock_logger

        validation_error = RequestValidationError([])

        response = await single_exception_handler(mock_request, validation_error)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        response_data = json_loads(response.body.decode('utf-8'))  # type: ignore
        assert response_data['error'] == 'Ошибка валидации'
        assert 'details' in response_data
        mock_logger.error.assert_called_once()

    @staticmethod
    async def test_sqlalchemy_error_handling():
        mock_request = MagicMock(spec=Request)
        mock_logger = MagicMock(spec=LoggerConf)
        mock_request.app.state.logger = mock_logger
        mock_request.url = "http://test.url"

        sql_error = SQLAlchemyError("Database error")

        response = await single_exception_handler(mock_request, sql_error)

        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        response_data = json_loads(response.body.decode('utf-8'))  # type: ignore
        assert response_data['error'] == 'Ошибка базы данных'
        assert response_data['details'] == 'Database error'
        mock_logger.error.assert_called_once()

    @staticmethod
    async def test_http_exception_handling():
        mock_request = MagicMock(spec=Request)
        mock_logger = MagicMock(spec=LoggerConf)
        mock_request.app.state.logger = mock_logger
        mock_request.url = "http://test.url"

        http_exception = HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Not found"
        )

        response = await single_exception_handler(mock_request, http_exception)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        response_data = json_loads(response.body.decode('utf-8'))  # type: ignore
        assert response_data['error'] == 'Внутренняя ошибка запроса'
        assert response_data['details'] == 'Not found'
        mock_logger.error.assert_called_once()

    @staticmethod
    async def test_generic_exception_handling():
        mock_request = MagicMock(spec=Request)
        mock_logger = MagicMock(spec=LoggerConf)
        mock_request.app.state.logger = mock_logger
        mock_request.url = "http://test.url"

        generic_exception = Exception("Generic error")

        response = await single_exception_handler(mock_request, generic_exception)

        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        response_data = json_loads(response.body.decode('utf-8'))  # type: ignore
        assert response_data['error'] == 'Ошибка сервера'
        assert response_data['details'] == 'Generic error'
        mock_logger.error.assert_called_once()

    @staticmethod
    async def test_logger_called_with_correct_parameters():
        mock_request = MagicMock(spec=Request)
        mock_logger = MagicMock(spec=LoggerConf)
        mock_request.app.state.logger = mock_logger
        mock_request.url = "http://test.url/path"

        class TestModel(BaseModel):
            value: int = Field(gt=0)

        try:
            TestModel(value=-1)
        except ValidationError as e:
            validation_error = e

        await single_exception_handler(mock_request, validation_error)  # noqa

        mock_logger.error.assert_called_once()
        call_args = mock_logger.error.call_args[0][0]
        assert "URL: http://test.url/path" in call_args
        assert "ERROR: Ошибка валидации" in call_args
        assert "DETAIL: " in call_args
