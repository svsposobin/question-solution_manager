from typing import Type, Optional

from fastapi import Form, Depends, HTTPException, status
from sqlalchemy import CursorResult, delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.databases.utils import async_db_session
from src.domains.answers.core.models import Answers
from src.domains.answers.core.schemas import AddAnswerResponseModel, AddAnswerValidationModel, \
    GetAnswerByIDResponseModel, GetAnswerByIdValidationModel, Answer, DeleteAnswerByIDResponseModel, \
    DeleteAnswerByIdValidationModel
from src.domains.questions.core.models import Questions


async def add_answer_for_question(
        # Не очень было понятно откуда получать параметры user_id и text, т.к text через Query невалидно и неудобно
        # При этом id явно указан в path, поэтому для остальных параметров был выбран Form
        id: int,  # noqa
        user_id: int = Form(
            default=1,
            description="Мок: Введите ID пользователя, создающего ответ. Приводит к ошибке базы данных, если"
                        " указать невалидного юзера, т.к в рабочей реализации должен будет браться автоматически"
        ),
        text: str = Form(description="Введите ответ на вопрос: Не менее 1 и не более 500 символов"),
        db_session: AsyncSession = Depends(async_db_session)
) -> AddAnswerResponseModel:
    """
        Так как не реализована аутентификация, только описана таблица users, user_id является мок-объектом
        В реальном использовании нужно получать 'юзера' от сессии или токенов
    """
    result: AddAnswerResponseModel = AddAnswerResponseModel()
    validation_attr: AddAnswerValidationModel = AddAnswerValidationModel(
        question_id=id,
        user_id=user_id,
        text=text
    )

    async with db_session.begin():  # Начинаем транзакцию для выполнения двух запросов в рамках одного
        question: Optional[Type[Questions]] = await db_session.get(Questions, id)  # type: ignore
        if not question:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Question not found"
            )

        new_answer: Answers = Answers(
            question_id=validation_attr.question_id,
            user_id=validation_attr.user_id,
            text=validation_attr.text
        )
        db_session.add(new_answer)

        result.detail = {"detail": "New answer added"}
        # Auto-commit или auto-rollback

        return result


async def get_answer_by_id(
        id: int,  # noqa
        db_session: AsyncSession = Depends(async_db_session)
) -> GetAnswerByIDResponseModel:
    result: GetAnswerByIDResponseModel = GetAnswerByIDResponseModel()
    validation_attrs: GetAnswerByIdValidationModel = GetAnswerByIdValidationModel(answer_id=id)  # Можно оптимизировать
    # Убрав result и validation_attrs как переменные

    answer: Optional[Answers] = await db_session.get(Answers, validation_attrs.answer_id)  # type: ignore
    if not answer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Answer not found"
        )

    result.detail = Answer(
        id=answer.id,
        user_id=answer.user_id,
        text=answer.text,
        created_at=answer.created_at
    )

    return result


async def delete_answer_by_id(
        id: int,  # noqa
        db_session: AsyncSession = Depends(async_db_session)
) -> DeleteAnswerByIDResponseModel:
    result: DeleteAnswerByIDResponseModel = DeleteAnswerByIDResponseModel()
    validation_attrs: DeleteAnswerByIdValidationModel = DeleteAnswerByIdValidationModel(answer_id=id)

    query: CursorResult = await db_session.execute(
        delete(Answers).where(Answers.id == validation_attrs.answer_id)
    )
    await db_session.commit()
    if query.rowcount == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Answer not found"
        )

    result.detail = "Answer successfully deleted"

    return result
