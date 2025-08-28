from uuid import uuid4 as gen_uuid4, UUID

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from src.databases.models import BaseMeta


class Users(BaseMeta):
    __tablename__: str = "users"

    name: Mapped[str] = mapped_column(String(100), nullable=False, sort_order=1)
    uuid: Mapped[UUID] = mapped_column(unique=True, nullable=False, default=gen_uuid4, sort_order=2)
