import enum
from src.core.database import Base
from sqlalchemy import String, Table, Column, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from sqlalchemy import DateTime, Enum
from typing import List, TYPE_CHECKING
from flask_jwt_extended import get_jwt_identity
from src.core.database import db

if TYPE_CHECKING:
    from src.core.board.issue import Issue
    from src.core.board.historical_site import HistoricalSite
    from src.core.board.review import Review

user_favorites = Table(
    "user_favorites",
    Base.metadata,
    Column("user_id", ForeignKey("users.id"), primary_key=True),
    Column("site_id", ForeignKey("historical_sites.id"), primary_key=True),
)


class UserRole(enum.Enum):
    STANDARD = "STANDARD"
    ADMIN = "ADMIN"
    EDITOR = "EDITOR"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    id_google: Mapped[str] = mapped_column(String(128), unique=True, nullable=True)
    email: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    last_name: Mapped[str] = mapped_column(String(64), nullable=False)
    picture: Mapped[str] = mapped_column(String(255), nullable=True)
    password: Mapped[str] = mapped_column(String(128), nullable=True)
    activo: Mapped[bool] = mapped_column(default=True, nullable=False)
    issues: Mapped[List["Issue"]] = relationship(back_populates="user")
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole), default=UserRole.STANDARD, nullable=False
    )
    favorite_sites: Mapped[List["HistoricalSite"]] = relationship(
        secondary=user_favorites, lazy="dynamic"
    )
    reviews: Mapped[List["Review"]] = relationship(back_populates="user")
    is_super_admin: Mapped[bool] = mapped_column(default=False, nullable=False)
    inserted_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email})>"

    @property
    def activo_str(self):
        return "SI" if self.activo else "NO"

    def is_admin(self):
        return self.role == UserRole.ADMIN or self.is_super_admin

    def add_favorite_site(self, site):
        """Añade un sitio a los favoritos del usuario"""
        if not self.is_favorite_site(site.id):
            self.favorite_sites.append(site)
            db.session.commit()

    def remove_favorite_site(self, site):
        """Remueve un sitio de los favoritos del usuario"""
        if self.is_favorite_site(site.id):
            self.favorite_sites.remove(site)
            db.session.commit()

    def get_favorite_sites_list(self):
        """Obtiene la lista de sitios favoritos como objetos"""
        return list(self.favorite_sites.all())
    def is_favorite_site(self, site_id):
        return self.favorite_sites.filter_by(id=site_id).count() > 0


