import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime
from typing import Sequence

from fastapi import HTTPException
from sqlalchemy import ScalarResult, CursorResult, delete, select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from src.domains.answers.core.models import Answers  # noqa

from src.domains.questions.versions.v1.dependencies import (
    get_questions,
    create_question,
    get_answers_for_question,
    delete_question
)
from src.domains.questions.core.schemas import (
    GetQuestionsResponseModel,
    CreateQuestionResponseModel,
    GetAllAnswersForQuestionResponseModel,
    QuestionAnswersResponseModel,
    DeleteQuestionResponseModel
)
from src.domains.questions.core.models import Questions
from src.domains.questions.core.constants import QUESTIONS_PER_PAGE


@pytest.mark.asyncio
class TestQuestionsDependencies:

    @staticmethod
    async def test_get_questions_success():
        mocked_session = AsyncMock(spec=AsyncSession)

        mock_question1 = Questions(id=1, text="Question 1", created_at=datetime(2023, 1, 1))
        mock_question2 = Questions(id=2, text="Question 2", created_at=datetime(2023, 1, 2))
        mock_questions: Sequence[Questions] = [mock_question1, mock_question2]

        mock_scalar_result = MagicMock(spec=ScalarResult)
        mock_scalar_result.all.return_value = mock_questions

        mocked_session.scalars.return_value = mock_scalar_result

        result = await get_questions(page=1, db_session=mocked_session)

        assert isinstance(result, GetQuestionsResponseModel)
        assert len(result.detail) == 2  # type: ignore
        assert result.detail[0].id == 1  # type: ignore
        assert result.detail[0].text == "Question 1"  # type: ignore
        assert result.detail[1].id == 2  # type: ignore
        assert result.detail[1].text == "Question 2"  # type: ignore

        mocked_session.scalars.assert_called_once()
        call_args = mocked_session.scalars.call_args[0][0]
        assert str(call_args) == str(
            select(Questions).offset(0).limit(QUESTIONS_PER_PAGE).order_by(Questions.created_at))

    @staticmethod
    async def test_get_questions_empty():
        mocked_session = AsyncMock(spec=AsyncSession)

        mock_scalar_result = MagicMock(spec=ScalarResult)
        mock_scalar_result.all.return_value = []

        mocked_session.scalars.return_value = mock_scalar_result

        result = await get_questions(page=1, db_session=mocked_session)

        assert isinstance(result, GetQuestionsResponseModel)
        assert result.detail == []

    @staticmethod
    async def test_create_question_success():
        mocked_session = AsyncMock(spec=AsyncSession)

        mocked_session.add = MagicMock()
        mocked_session.commit = AsyncMock()
        mocked_session.refresh = AsyncMock(
            side_effect=lambda q: setattr(q, 'id', 1) or setattr(q, 'created_at', datetime(2023, 1, 1)))  # type: ignore

        result = await create_question(text="New Question", db_session=mocked_session)

        assert isinstance(result, CreateQuestionResponseModel)
        assert result.detail.id == 1  # type: ignore
        assert result.detail.text == "New Question"  # type: ignore

        mocked_session.add.assert_called_once()
        mocked_session.commit.assert_called_once()
        mocked_session.refresh.assert_called_once()

    @staticmethod
    async def test_get_answers_for_question_success():
        mocked_session = AsyncMock(spec=AsyncSession)

        mock_answer1 = MagicMock(id=1, user_id=1, text="Answer 1")
        mock_answer2 = MagicMock(id=2, user_id=2, text="Answer 2")

        mock_question = Questions(
            id=1,
            text="Question",
            created_at=datetime(2023, 1, 1),
            answers=[mock_answer1, mock_answer2]
        )

        mock_scalar_result = MagicMock(spec=ScalarResult)
        mock_scalar_result.first.return_value = mock_question

        mocked_session.scalars.return_value = mock_scalar_result

        result = await get_answers_for_question(id=1, db_session=mocked_session)

        assert isinstance(result, GetAllAnswersForQuestionResponseModel)
        assert isinstance(result.detail, QuestionAnswersResponseModel)
        assert result.detail.question.id == 1  # type: ignore
        assert result.detail.question.text == "Question"  # type: ignore
        assert len(result.detail.answers) == 2  # type: ignore
        assert result.detail.answers[0].id == 1  # type: ignore
        assert result.detail.answers[0].text == "Answer 1"  # type: ignore
        assert result.detail.answers[1].id == 2  # type: ignore
        assert result.detail.answers[1].text == "Answer 2"  # type: ignore

        mocked_session.scalars.assert_called_once()
        call_args = mocked_session.scalars.call_args[0][0]
        assert str(call_args) == str(
            select(Questions).options(selectinload(Questions.answers)).where(Questions.id == 1))

    @staticmethod
    async def test_get_answers_for_question_not_found():
        mocked_session = AsyncMock(spec=AsyncSession)

        mock_scalar_result = MagicMock(spec=ScalarResult)
        mock_scalar_result.first.return_value = None

        mocked_session.scalars.return_value = mock_scalar_result

        with pytest.raises(HTTPException) as exc:
            await get_answers_for_question(id=999, db_session=mocked_session)

        assert exc.value.status_code == 404
        assert exc.value.detail == "Question not found"

    @staticmethod
    async def test_delete_question_success():
        mocked_session = AsyncMock(spec=AsyncSession)

        mock_cursor_result = MagicMock(spec=CursorResult)
        mock_cursor_result.rowcount = 1

        mocked_session.execute.return_value = mock_cursor_result
        mocked_session.commit = AsyncMock()

        result = await delete_question(id=1, db_session=mocked_session)

        assert isinstance(result, DeleteQuestionResponseModel)
        assert result.detail == {"detail": "Question with all answers successfully deleted"}

        mocked_session.execute.assert_called_once()
        call_args = mocked_session.execute.call_args[0][0]
        assert str(call_args) == str(delete(Questions).where(Questions.id == 1))
        mocked_session.commit.assert_called_once()

    @staticmethod
    async def test_delete_question_not_found():
        mocked_session = AsyncMock(spec=AsyncSession)

        mock_cursor_result = MagicMock(spec=CursorResult)
        mock_cursor_result.rowcount = 0

        mocked_session.execute.return_value = mock_cursor_result
        mocked_session.commit = AsyncMock()

        with pytest.raises(HTTPException) as exc:
            await delete_question(id=999, db_session=mocked_session)

        assert exc.value.status_code == 404
        assert exc.value.detail == "Question not found"
