import pytest
from pydantic import ValidationError
from src.domains.questions.core.schemas import (
    GetQuestionsValidationModel,
    CreateQuestionValidationModel,
    GetAllAnswersValidationModel,
    DeleteQuestionValidationModel
)


class TestQuestionsValidationSchemas:

    @staticmethod
    def test_get_questions_validation_valid():
        valid_data = {"page": 1}
        model = GetQuestionsValidationModel(**valid_data)
        assert model.page == 1

        valid_data = {"page": 100}
        model = GetQuestionsValidationModel(**valid_data)
        assert model.page == 100

    @staticmethod
    def test_get_questions_validation_invalid():
        with pytest.raises(ValidationError):
            GetQuestionsValidationModel(page=0)

        with pytest.raises(ValidationError):
            GetQuestionsValidationModel(page=-1)

    @staticmethod
    def test_create_question_validation_valid():
        valid_data = {"text": "Valid question?"}
        model = CreateQuestionValidationModel(**valid_data)
        assert model.text == "Valid question?"

        valid_data = {"text": "   Trimmed question?   "}
        model = CreateQuestionValidationModel(**valid_data)
        assert model.text == "Trimmed question?"

    @staticmethod
    def test_create_question_validation_invalid():
        with pytest.raises(ValidationError):
            CreateQuestionValidationModel(text="A")

        with pytest.raises(ValidationError):
            CreateQuestionValidationModel(text="A" * 101)

        with pytest.raises(ValidationError):
            CreateQuestionValidationModel(text='""""')

        with pytest.raises(ValidationError):
            CreateQuestionValidationModel(text="!")

        with pytest.raises(ValidationError):
            CreateQuestionValidationModel(text=" ")

    @staticmethod
    def test_get_all_answers_validation_valid():
        valid_data = {"id": 1}
        model = GetAllAnswersValidationModel(**valid_data)
        assert model.id == 1

        valid_data = {"id": 999}
        model = GetAllAnswersValidationModel(**valid_data)
        assert model.id == 999

    @staticmethod
    def test_get_all_answers_validation_invalid():
        with pytest.raises(ValidationError):
            GetAllAnswersValidationModel(id=0)

        with pytest.raises(ValidationError):
            GetAllAnswersValidationModel(id=-1)

    @staticmethod
    def test_delete_question_validation_valid():
        valid_data = {"id": 1}
        model = DeleteQuestionValidationModel(**valid_data)
        assert model.id == 1

        valid_data = {"id": 999}
        model = DeleteQuestionValidationModel(**valid_data)
        assert model.id == 999

    @staticmethod
    def test_delete_question_validation_invalid():
        with pytest.raises(ValidationError):
            DeleteQuestionValidationModel(id=0)

        with pytest.raises(ValidationError):
            DeleteQuestionValidationModel(id=-1)

    @staticmethod
    def test_base_validation_empty_strings():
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
                    CreateQuestionValidationModel(text=input_value)

            else:
                model = CreateQuestionValidationModel(text=input_value)
                assert model.text == expected
