import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import CursorResult, delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.domains.answers.core.models import Answers
from src.domains.answers.core.schemas import (
    AddAnswerResponseModel,
    GetAnswerByIDResponseModel,
    DeleteAnswerByIDResponseModel
)
from src.domains.answers.versions.v1.dependencies import (
    add_answer_for_question,
    get_answer_by_id,
    delete_answer_by_id
)
from src.domains.questions.core.models import Questions


@pytest.mark.asyncio
class TestAnswersDependencies:

    @staticmethod
    async def test_add_answer_for_question_success():
        mocked_session = AsyncMock(spec=AsyncSession)

        # Mock the context manager for begin
        mock_begin = AsyncMock()
        mock_begin.__aenter__ = AsyncMock(return_value=None)
        mock_begin.__aexit__ = AsyncMock(return_value=None)
        mocked_session.begin.return_value = mock_begin

        # Mock get question
        mock_question = MagicMock(id=1)
        mocked_session.get = AsyncMock(return_value=mock_question)

        # Mock add
        mocked_session.add = MagicMock()

        result = await add_answer_for_question(id=1, user_id=1, text="Test Answer", db_session=mocked_session)

        assert isinstance(result, AddAnswerResponseModel)
        assert result.detail == {"detail": "New answer added"}

        mocked_session.get.assert_called_once_with(Questions, 1)
        mocked_session.add.assert_called_once()
        mocked_session.begin.assert_called_once()

    @staticmethod
    async def test_add_answer_for_question_question_not_found():
        mocked_session = AsyncMock(spec=AsyncSession)

        # Mock the context manager for begin
        mock_begin = AsyncMock()
        mock_begin.__aenter__ = AsyncMock(return_value=None)
        mock_begin.__aexit__ = AsyncMock(return_value=None)
        mocked_session.begin.return_value = mock_begin

        # Mock get question not found
        mocked_session.get = AsyncMock(return_value=None)

        with pytest.raises(HTTPException) as exc:
            await add_answer_for_question(id=999, user_id=1, text="Test Answer", db_session=mocked_session)

        assert exc.value.status_code == 404
        assert exc.value.detail == "Question not found"

        mocked_session.get.assert_called_once_with(Questions, 999)
        mocked_session.add.assert_not_called()

    @staticmethod
    async def test_get_answer_by_id_success():
        mocked_session = AsyncMock(spec=AsyncSession)

        mock_answer = MagicMock()
        mock_answer.id = 1
        mock_answer.user_id = 1
        mock_answer.text = "Test Answer"
        mock_answer.created_at = datetime(2023, 1, 1)

        mocked_session.get = AsyncMock(return_value=mock_answer)

        result = await get_answer_by_id(id=1, db_session=mocked_session)

        assert isinstance(result, GetAnswerByIDResponseModel)
        assert result.detail.id == 1  # type: ignore
        assert result.detail.user_id == 1  # type: ignore
        assert result.detail.text == "Test Answer"  # type: ignore
        assert result.detail.created_at == datetime(2023, 1, 1)  # type: ignore

        mocked_session.get.assert_called_once_with(Answers, 1)

    @staticmethod
    async def test_get_answer_by_id_not_found():
        mocked_session = AsyncMock(spec=AsyncSession)

        mocked_session.get = AsyncMock(return_value=None)

        with pytest.raises(HTTPException) as exc:
            await get_answer_by_id(id=999, db_session=mocked_session)

        assert exc.value.status_code == 404
        assert exc.value.detail == "Answer not found"

        mocked_session.get.assert_called_once_with(Answers, 999)

    @staticmethod
    async def test_delete_answer_by_id_success():
        mocked_session = AsyncMock(spec=AsyncSession)

        mock_cursor_result = MagicMock(spec=CursorResult)
        mock_cursor_result.rowcount = 1

        mocked_session.execute = AsyncMock(return_value=mock_cursor_result)
        mocked_session.commit = AsyncMock()

        result = await delete_answer_by_id(id=1, db_session=mocked_session)

        assert isinstance(result, DeleteAnswerByIDResponseModel)
        assert result.detail == "Answer successfully deleted"

        mocked_session.execute.assert_called_once()
        call_args = mocked_session.execute.call_args[0][0]
        assert str(call_args) == str(delete(Answers).where(Answers.id == 1))
        mocked_session.commit.assert_called_once()

    @staticmethod
    async def test_delete_answer_by_id_not_found():
        mocked_session = AsyncMock(spec=AsyncSession)

        mock_cursor_result = MagicMock(spec=CursorResult)
        mock_cursor_result.rowcount = 0

        mocked_session.execute = AsyncMock(return_value=mock_cursor_result)
        mocked_session.commit = AsyncMock()

        with pytest.raises(HTTPException) as exc:
            await delete_answer_by_id(id=999, db_session=mocked_session)

        assert exc.value.status_code == 404
        assert exc.value.detail == "Answer not found"

        mocked_session.execute.assert_called_once()
        mocked_session.commit.assert_called_once()
