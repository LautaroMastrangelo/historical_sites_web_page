from src.core.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Table, Column
from datetime import datetime, timezone
from sqlalchemy import DateTime, ForeignKey
from typing import List, TYPE_CHECKING
from geoalchemy2.types import Geometry
from geoalchemy2.shape import to_shape

if TYPE_CHECKING:
    from src.core.auth.user import User
    from src.core.board.label import Label

issues_labels = Table(
    "issues_labels",
    Base.metadata,
    Column("issue_id", ForeignKey("issues.id"), primary_key=True),
    Column("label_id", ForeignKey("labels.id"), primary_key=True),
)


class Issue(Base):
    __tablename__ = "issues"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(nullable=False)
    title: Mapped[str] = mapped_column(nullable=True)
    description: Mapped[str] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(nullable=False, default="open")
    labels: Mapped[List["Label"]] = relationship(secondary=issues_labels)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=True)
    user: Mapped["User"] = relationship(back_populates="issues")

    inserted_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    location: Mapped[str] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326), nullable=True
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def __repr__(self):
        return f"<Issue(id={self.id}, title={self.title}, status={self.status})>"

    @property
    def lat(self) -> float:
        """Devuelve la latitud del punto"""
        if self.location:
            punto = to_shape(self.location)
            return punto.y
        return None

    @property
    def lon(self) -> float:
        """Devuelve la longitud del punto"""
        if self.location:
            punto = to_shape(self.location)
            return punto.x
        return None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "lat": self.lat,
            "lon": self.lon,
            "inserted_at": self.inserted_at.isoformat() if self.inserted_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
