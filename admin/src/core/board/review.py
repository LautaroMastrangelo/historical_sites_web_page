import enum
from src.core.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text, Float, ForeignKey, DateTime, Enum
from datetime import datetime, timezone
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.core.auth.user import User
    from src.core.board.historical_site import HistoricalSite


class ReviewStatus(enum.Enum):
    PENDIENTE = "PENDIENTE"
    APROBADA = "APROBADA"
    RECHAZADA = "RECHAZADA"


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    site_id: Mapped[int] = mapped_column(ForeignKey("historical_sites.id"), nullable=False)

    rating: Mapped[float] = mapped_column(Float, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    status: Mapped[ReviewStatus] = mapped_column(
        Enum(ReviewStatus), default=ReviewStatus.PENDIENTE, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    moderated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=True
    )

    rejection_message: Mapped[str] = mapped_column(Text, nullable=True)
    
    user: Mapped["User"] = relationship("User", back_populates="reviews")
    site: Mapped["HistoricalSite"] = relationship("HistoricalSite", back_populates="reviews")
    
    def __repr__(self):
        return f"<Review(id={self.id}, user_id={self.user_id}, site_id={self.site_id}, rating={self.rating})>"
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "rating": float(self.rating),
            "content": self.content,
            "status": self.status.value,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "moderated_at": self.moderated_at.isoformat() if self.moderated_at else None,
            "user": {
                "id": self.user.id,
                "name": self.user.name,
                "last_name": self.user.last_name,
                "email": self.user.email
            } if self.user else None,
            "site": {
                "id": self.site.id,
                "name": self.site.name
            } if self.site else None
        }