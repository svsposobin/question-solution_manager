from typing import Sequence, Optional

from fastapi import Query, Depends, HTTPException, status, Form
from sqlalchemy import ScalarResult, select, CursorResult, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.domains.answers.core.schemas import Answer
from src.domains.questions.core.constants import QUESTIONS_PER_PAGE
from src.domains.questions.core.schemas import (
    GetQuestionsResponseModel,
    GetQuestionsValidationModel,
    Question,
    CreateQuestionResponseModel,
    CreateQuestionValidationModel,
    QuestionAnswersResponseModel,
    GetAllAnswersForQuestionResponseModel,
    GetAllAnswersValidationModel,
    DeleteQuestionResponseModel,
    DeleteQuestionValidationModel
)
from src.databases.utils import async_db_session
from src.domains.questions.core.models import Questions


async def get_questions(
        page: int = Query(default=1, description=f"Get questions, max per page-> {QUESTIONS_PER_PAGE}"),
        db_session: AsyncSession = Depends(async_db_session)
) -> GetQuestionsResponseModel:
    result: GetQuestionsResponseModel = GetQuestionsResponseModel()
    validation_attrs: GetQuestionsValidationModel = GetQuestionsValidationModel(page=page)

    limit: int = QUESTIONS_PER_PAGE
    offset: int = (validation_attrs.page - 1) * QUESTIONS_PER_PAGE

    query: ScalarResult[Questions] = await db_session.scalars(
        select(Questions).offset(offset).limit(limit).order_by(Questions.created_at)
    )
    questions: Sequence[Questions] = query.all()

    if not questions:
        return result

    result.detail.extend(  # type: ignore
        Question(id=question.id, text=question.text, created_at=question.created_at)
        for question in questions
    )

    return result


async def create_question(
        text: str = Form(description="Опишите свой вопрос, максимум 100 символов"),
        db_session: AsyncSession = Depends(async_db_session)
) -> CreateQuestionResponseModel:
    result: CreateQuestionResponseModel = CreateQuestionResponseModel()
    validation_attrs: CreateQuestionValidationModel = CreateQuestionValidationModel(text=text)

    new_question: Questions = Questions(
        text=validation_attrs.text
    )
    db_session.add(new_question)

    await db_session.commit()
    await db_session.refresh(new_question)

    result.detail = Question(
        id=new_question.id,
        text=validation_attrs.text,
        created_at=new_question.created_at
    )

    return result


async def get_answers_for_question(
        id: int,  # noqa
        db_session: AsyncSession = Depends(async_db_session)
) -> GetAllAnswersForQuestionResponseModel:
    result: GetAllAnswersForQuestionResponseModel = GetAllAnswersForQuestionResponseModel()

    validation_attrs: GetAllAnswersValidationModel = GetAllAnswersValidationModel(id=id)

    query: ScalarResult[Questions] = await db_session.scalars(
        select(Questions)
        .options(selectinload(Questions.answers))
        .where(Questions.id == validation_attrs.id)
    )
    question: Optional[Questions] = query.first()

    if not question:
        raise HTTPException(
            detail="Question not found",
            status_code=status.HTTP_404_NOT_FOUND
        )

    result.detail = QuestionAnswersResponseModel(
        question=Question(
            id=question.id,
            text=question.text,
            created_at=question.created_at
        ),
        answers=[
            Answer(
                id=answer.id,
                user_id=answer.user_id,
                text=answer.text
            ) for answer in question.answers
        ]
    )

    return result


async def delete_question(
        id: int,  # noqa
        db_session: AsyncSession = Depends(async_db_session)
) -> DeleteQuestionResponseModel:
    result: DeleteQuestionResponseModel = DeleteQuestionResponseModel()
    validation_attrs: DeleteQuestionValidationModel = DeleteQuestionValidationModel(id=id)

    query: CursorResult = await db_session.execute(
        delete(Questions).where(Questions.id == validation_attrs.id)
    )
    await db_session.commit()
    if query.rowcount == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )

    result.detail = {"detail": "Question with all answers successfully deleted"}

    return result
