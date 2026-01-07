from typing import TYPE_CHECKING, List
from src.core.database import Base
from sqlalchemy.orm import Mapped, mapped_column, validates, relationship
from sqlalchemy import String, DateTime, Table, Column, ForeignKey 
from datetime import datetime, timezone

if TYPE_CHECKING:
    from src.core.board.historical_site import HistoricalSite

site_tags = Table(
    "site_tags",
    Base.metadata,
    Column("site_id", ForeignKey("historical_sites.id"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id"), primary_key=True),
)


class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    sites: Mapped[List["HistoricalSite"]] = relationship(
        secondary=site_tags, back_populates="tags"
    )

    inserted_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self):
        return f"<Tag(id={self.id}, name={self.name}, slug={self.slug})>"
    


    
    


