from src.core.database import Base, db
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Column, Table, ForeignKey
from datetime import datetime, timezone
from sqlalchemy import DateTime, Boolean, SmallInteger, Date
from geoalchemy2.types import Geography
from geoalchemy2.shape import to_shape
from typing import List, TYPE_CHECKING
from src.core.tag.tag import site_tags

if TYPE_CHECKING:
    from src.core.tag.tag import Tag
    from src.core.images.site_image import SiteImage
    from src.core.board.review import Review   

class HistoricalSite(Base):
    __tablename__ = "historical_sites"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(nullable=False)
    brief_description: Mapped[str] = mapped_column(nullable=False)
    full_description: Mapped[str] = mapped_column(nullable=False)
    city: Mapped[str] = mapped_column(nullable=False)
    province: Mapped[str] = mapped_column(nullable=False)
    geographic_location: Mapped[str] = mapped_column(
        Geography(geometry_type="POINT", srid=4326), nullable=False
    )
    state_of_conservation: Mapped[str] = mapped_column(nullable=False)
    year_of_inauguration: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    category: Mapped[str] = mapped_column(nullable=True)
    registration_date: Mapped[datetime] = mapped_column(Date, nullable=False)
    visible: Mapped[bool] = mapped_column(Boolean, default=True)
    rating: Mapped[float] = mapped_column(nullable=False, default=0.0)
    visits: Mapped[int] = mapped_column(default=0)

    
    tags: Mapped[List["Tag"]] = relationship(
        secondary=site_tags, back_populates="sites"
    )
    images: Mapped[List["SiteImage"]] = relationship(
        "SiteImage",
        back_populates="site",
        cascade="all, delete-orphan",
        lazy="dynamic"
    )

    @property
    def cover(self) -> "SiteImage":
        """Devuelve la imagen marcada como portada (is_cover=True).
        Maneja tanto `images` como `dynamic` Query como listas ya cargadas.
        """
        imgs = getattr(self, "images", None)
        if imgs is None:
            return None

        try:
            if hasattr(imgs, "filter_by"):
                return imgs.filter_by(is_cover=True).first()
        except Exception:
            pass

        for img in imgs or []:
            if getattr(img, "is_cover", False):
                return img
        return None
    reviews: Mapped[List["Review"]] = relationship(back_populates="site")

    inserted_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def __repr__(self):
        return f"<HistoricalSite(id={self.id}, name={self.name})>"

    
    @property
    def lat(self) -> float:
        if self.geographic_location:
            punto = to_shape(self.geographic_location)
            return punto.y
        return None

    @property
    def lon(self) -> float:
        if self.geographic_location:
            punto = to_shape(self.geographic_location)
            return punto.x
        return None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "brief_description": self.brief_description,
            "full_description": self.full_description,
            "city": self.city,
            "province": self.province,
            "lat": self.lat,
            "lon": self.lon,
            "state_of_conservation": self.state_of_conservation,
            "year_of_inauguration": self.year_of_inauguration,
            "category": self.category,
            "registration_date": self.registration_date.isoformat() if self.registration_date else None,
            "visible": bool(self.visible),
            "rating": float(self.rating),
            "inserted_at": self.inserted_at.isoformat() if self.inserted_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "tags": [
                {
                    "id": tag.id,
                    "name": tag.name,
                    "slug": tag.slug
                }
                for tag in self.tags
            ],
            "visits":self.visits,
            "cover": (self.cover.to_dict() if self.cover else None),
            "images": [
                img.to_dict()
                for img in (
                    (self.images.all() if hasattr(self.images, "filter_by") else list(self.images or []))
                )
            ],
        }

    def increment_visits(self):
        self.visits += 1
        db.session.commit()