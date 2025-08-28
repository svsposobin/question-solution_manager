import pytest
from pydantic import ValidationError
from src.domains.answers.core.schemas import (
    AddAnswerValidationModel,
    GetAnswerByIdValidationModel,
    DeleteAnswerByIdValidationModel
)


class TestAnswersValidationSchemas:

    @staticmethod
    def test_add_answer_validation_valid():
        valid_data = {"question_id": 1, "user_id": 1, "text": "Valid answer"}
        model = AddAnswerValidationModel(**valid_data)  # type: ignore
        assert model.question_id == 1
        assert model.user_id == 1
        assert model.text == "Valid answer"

        valid_data = {"question_id": 1, "user_id": 1, "text": "   Trimmed answer   "}
        model = AddAnswerValidationModel(**valid_data)  # type: ignore
        assert model.text == "Trimmed answer"

    @staticmethod
    def test_add_answer_validation_invalid():
        with pytest.raises(ValidationError):
            AddAnswerValidationModel(question_id=0, user_id=1, text="Test answer")

        with pytest.raises(ValidationError):
            AddAnswerValidationModel(question_id=1, user_id=0, text="Test answer")

        with pytest.raises(ValidationError):
            AddAnswerValidationModel(question_id=1, user_id=1, text="")

        with pytest.raises(ValidationError):
            AddAnswerValidationModel(question_id=1, user_id=1, text="A" * 501)

        with pytest.raises(ValidationError):
            AddAnswerValidationModel(question_id=1, user_id=1, text='""""')

        with pytest.raises(ValidationError):
            AddAnswerValidationModel(question_id=1, user_id=1, text="!")

        with pytest.raises(ValidationError):
            AddAnswerValidationModel(question_id=1, user_id=1, text=" ")

    @staticmethod
    def test_get_answer_by_id_validation_valid():
        valid_data = {"answer_id": 1}
        model = GetAnswerByIdValidationModel(**valid_data)
        assert model.answer_id == 1

        valid_data = {"answer_id": 999}
        model = GetAnswerByIdValidationModel(**valid_data)
        assert model.answer_id == 999

    @staticmethod
    def test_get_answer_by_id_validation_invalid():
        with pytest.raises(ValidationError):
            GetAnswerByIdValidationModel(answer_id=0)

        with pytest.raises(ValidationError):
            GetAnswerByIdValidationModel(answer_id=-1)

    @staticmethod
    def test_delete_answer_by_id_validation_valid():
        valid_data = {"answer_id": 1}
        model = DeleteAnswerByIdValidationModel(**valid_data)
        assert model.answer_id == 1

        valid_data = {"answer_id": 999}
        model = DeleteAnswerByIdValidationModel(**valid_data)
        assert model.answer_id == 999

    @staticmethod
    def test_delete_answer_by_id_validation_invalid():
        with pytest.raises(ValidationError):
            DeleteAnswerByIdValidationModel(answer_id=0)

        with pytest.raises(ValidationError):
            DeleteAnswerByIdValidationModel(answer_id=-1)

    @staticmethod
    def test_add_answer_base_validation_empty_strings():
        test_cases = [
            ("", None),
            ("   ", None),
            ("\t\n", None),
            ("valid", "valid"),
            ("  valid  ", "valid"),
        ]

        for input_value, expected in test_cases:
            if expected is None:
                with pytest.raises(ValidationError):
                    AddAnswerValidationModel(question_id=1, user_id=1, text=input_value)

            else:
                model = AddAnswerValidationModel(question_id=1, user_id=1, text=input_value)
                assert model.text == expected
