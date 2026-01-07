from datetime import datetime, timezone, timedelta
from sqlalchemy import Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import Base
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from src.core.auth.user import User

class FeatureFlags(Base):
    __tablename__ = "feature_flags"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    message: Mapped[str] = mapped_column(String(255), nullable=True)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone(timedelta(hours=-3))),
        onupdate=lambda: datetime.now(timezone(timedelta(hours=-3))),
    )

    updated_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    
    updated_by: Mapped[Optional["User"]] = relationship("User", foreign_keys=[updated_by_id])

    def toggle(self, user: "User", message: Optional[str] = None):
        if not self.enabled and message:
            self.message = message
        elif self.enabled:
            self.message = None
            
        self.enabled = not self.enabled
        self.updated_by = user
        
        from src.core.database import db
        db.session.commit()
    
    @classmethod
    def get_all(cls):
        from src.core.database import db
        return db.session.query(cls).all()
    
    @classmethod
    def get_by_id(cls, flag_id):
        from src.core.database import db
        return db.session.query(cls).get(flag_id)
    
    @classmethod
    def create(cls, name, description):
        from src.core.database import db
        flag = cls(name=name, description=description)
        db.session.add(flag)
        db.session.commit()
        return flag
    
