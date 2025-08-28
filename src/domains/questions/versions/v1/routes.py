from fastapi import APIRouter, Depends

from src.domains.questions.core.schemas import GetQuestionsResponseModel, CreateQuestionResponseModel, \
    GetAllAnswersForQuestionResponseModel, DeleteQuestionResponseModel
from src.domains.questions.versions.v1.dependencies import (
    get_questions as get_questions_dependency,
    create_question as create_question_dependency,
    get_answers_for_question as get_answers_for_question_dependency,
    delete_question as delete_question_dependency
)

router: APIRouter = APIRouter(prefix="/api/v1", tags=["QUESTIONS_API_V1"])


@router.get(path="/questions/", name="get_questions")
async def get_questions(
        result: GetQuestionsResponseModel = Depends(get_questions_dependency)
):
    return result.detail


@router.post(path="/questions/", name="create_question")
async def create_question(
        result: CreateQuestionResponseModel = Depends(create_question_dependency)
):
    return result.detail


@router.get(
    path="/questions/{id}",
    name="get_question_with_answers",
    description="{id} -> ID Вопроса в базе данных"
)
async def get_question(
        result: GetAllAnswersForQuestionResponseModel = Depends(get_answers_for_question_dependency)
):
    return result.detail


@router.delete(
    path="/questions/{id}",
    name="delete_question",
    description="{id} -> ID Вопроса в базе данных"
)
async def delete_question(
        result: DeleteQuestionResponseModel = Depends(delete_question_dependency)
):
    return result.detail
