from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from src.core.database import Base


class SiteImage(Base):
    __tablename__ = "site_images"
    __table_args__ = (Index("ix_site_images_site_id", "site_id"),)

    id = Column(Integer, primary_key=True)
    site_id = Column(Integer, ForeignKey("historical_sites.id"), nullable=False)
    object_name = Column(String(512), nullable=False)
    url = Column(String(1024), nullable=False)
    filename = Column(String(255), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(String(1024), nullable=True)
    order = Column("order_index", Integer, default=0)
    is_cover = Column(Boolean, default=False)
    front_page = Column(String(1024))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    site = relationship("HistoricalSite", back_populates="images")

    def to_dict(self):
        return {
            "id": self.id,
            "site_id": self.site_id,
            "object_name": self.object_name,
            "url": self.url,
            "filename": self.filename,
            "title": self.title,
            "description": self.description,
            "order": self.order,
            "is_cover": self.is_cover,
            "front_page": self.front_page,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self):
        return f"<SiteImage id={self.id} site_id={self.site_id} title={self.title}>"


def set_cover_for_site(site_id: int, image_id: int):
    """
    Marcar image_id como portada del sitio site_id.
    Desmarca cualquier otra portada del mismo sitio y usa front_page para almacenar la URL final.
    """
    from src.core.database import db
    
    img = db.session.query(SiteImage).filter(SiteImage.id == image_id, SiteImage.site_id == site_id).first()
    if not img:
        raise LookupError("Imagen no encontrada")
    
    try:
        db.session.query(SiteImage).filter(SiteImage.site_id == site_id).update({"is_cover": False, "front_page": None}, synchronize_session=False)
        img.is_cover = True
        img.front_page = img.url
        img.updated_at = datetime.utcnow()
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return img
