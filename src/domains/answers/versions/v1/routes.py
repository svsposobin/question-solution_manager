from fastapi import APIRouter, Depends

from src.domains.answers.core.schemas import (
    AddAnswerResponseModel,
    GetAnswerByIDResponseModel,
    DeleteAnswerByIDResponseModel
)
from src.domains.answers.versions.v1.dependencies import (
    add_answer_for_question as add_answer_for_question_dependency,
    get_answer_by_id as get_answer_by_id_dependency,
    delete_answer_by_id as delete_answer_by_id_dependency
)

router: APIRouter = APIRouter(prefix="/api/v1", tags=["ANSWERS_API_V1"])


@router.post(
    path="/questions/{id}/answers/",
    name="add_answer_for_question",
    description="{id} -> ID Ответа в Базе Данных"
)
async def add_answer_for_question(
        result: AddAnswerResponseModel = Depends(add_answer_for_question_dependency)
):
    return result.detail


@router.get(
    path="/answers/{id}",
    name="get_answer_by_id",
    description="{id} -> ID Ответа в Базе Данных"
)
async def get_answer_by_id(
        result: GetAnswerByIDResponseModel = Depends(get_answer_by_id_dependency)
):
    return result.detail


@router.delete(
    path="/answers/{id}",
    name="delete_answer_by_id",
    description="{id} -> ID Ответа в Базе Данных"
)
async def delete_answer_by_id(
        result: DeleteAnswerByIDResponseModel = Depends(delete_answer_by_id_dependency)
):
    return result.detail
