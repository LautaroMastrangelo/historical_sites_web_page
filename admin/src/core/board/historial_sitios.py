import enum
from datetime import datetime, timezone, timedelta
from sqlalchemy import Integer, String, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import Base
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from src.core.auth.user import User
    from src.core.board.historical_site import HistoricalSite


class AuditActionType(enum.Enum):
    CREACION = "CREACION"
    EDICION = "EDICION"
    ELIMINACION = "ELIMINACION"
    CAMBIO_DE_ESTADO = "CAMBIO_DE_ESTADO"
    CAMBIO_DE_TAGS = "CAMBIO_DE_TAGS"


class HistoricalSiteAudit(Base):
    __tablename__ = "historial_sitios_auditoria"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    historical_site_id: Mapped[int] = mapped_column(ForeignKey("historical_sites.id", ondelete="SET NULL"), nullable=True)
    historical_site: Mapped[Optional["HistoricalSite"]] = relationship("HistoricalSite", foreign_keys=[historical_site_id])
    
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    user: Mapped["User"] = relationship("User", foreign_keys=[user_id])
    
    timestamp: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone(timedelta(hours=-3))),
        nullable=False
    )
    
    action_type: Mapped[AuditActionType] = mapped_column(
        Enum(AuditActionType), 
        nullable=False
    )
    
    @classmethod
    def crear(cls, historical_site_id: int, user_id: int, action_type: AuditActionType):
        from src.core.database import db
        
        audit_entry = cls(
            historical_site_id=historical_site_id,
            user_id=user_id,
            action_type=action_type
        )
        
        db.session.add(audit_entry)
        db.session.commit()
        return audit_entry
    
    def list_all(cls):
        from src.core.database import db
        return db.session.query(cls).all()