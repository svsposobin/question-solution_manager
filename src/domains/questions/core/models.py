from typing import List, TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.databases.models import BaseMeta

if TYPE_CHECKING:
    from src.domains.answers.core.models import Answers


class Questions(BaseMeta):
    __tablename__: str = "questions"

    text: Mapped[str] = mapped_column(String(100), nullable=False, sort_order=1)

    # Relationships
    answers: Mapped[List["Answers"]] = relationship(
        "Answers",
        back_populates="question",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
