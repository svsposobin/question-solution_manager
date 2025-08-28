from typing import TYPE_CHECKING

from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.databases.models import BaseMeta

if TYPE_CHECKING:
    from src.domains.questions.core.models import Questions


class Answers(BaseMeta):
    __tablename__: str = "answers"

    question_id: Mapped[int] = mapped_column(
        ForeignKey(column="questions.id", ondelete="CASCADE"),
        nullable=False,
        sort_order=1
    )
    user_id: Mapped[int] = mapped_column(ForeignKey(column="users.id"), nullable=False, sort_order=2)
    text: Mapped[str] = mapped_column(String(500), nullable=False, sort_order=3)

    # Relationships
    question: Mapped["Questions"] = relationship("Questions", back_populates="answers")
