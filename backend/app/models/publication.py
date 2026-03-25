from datetime import date, datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Integer, String, Text, func

from app.database import Base

class PublicationOrm(Base):
    __tablename__ = "publications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(250), nullable=False)
    kind: Mapped[str] = mapped_column(String(20), nullable=False)
    category_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("categories.id", ondelete="RESTRICT"),
        nullable=False,
    )
    editor_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    published_date: Mapped[date] = mapped_column(Date, nullable=False)
    views: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    # HTML-содержимое газеты/журнала
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    # JSON-строка массива ссылок на фото
    photos_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Чтобы `from_attributes=True` в Pydantic-слое не триггерил lazy-load в async-контексте.
    category: Mapped["Category"] = relationship(
        back_populates="publications",
        lazy="joined",
    )
    editor: Mapped["User"] = relationship(
        back_populates="publications",
        lazy="joined",
    )

    # Связанные поля, которые нужны для схем витрины.
    @property
    def category_name(self) -> str | None:
        return getattr(self.category, "name", None)

    @property
    def editor_full_name(self) -> str | None:
        return getattr(self.editor, "full_name", None)

    @property
    def editor_email(self) -> str | None:
        return getattr(self.editor, "email", None)

    @property
    def author_id(self) -> int:
        return int(self.editor_id)

    __table_args__ = (
        CheckConstraint("title <> ''", name="check_publications_title_non_empty"),
        CheckConstraint(
            "views >= 0", name="check_publications_views_non_negative"
        ),
        CheckConstraint(
            "kind in ('newspaper','magazine')",
            name="check_publications_kind_values",
        ),
    )