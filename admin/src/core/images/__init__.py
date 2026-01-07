from flask import (
    current_app, url_for, flash
)
from src.core.images.minio_clients import upload_bytes, delete_file
from .site_image import SiteImage
from src.core.database import db
import uuid
from io import BytesIO
from minio.error import S3Error
from uuid import uuid4
import os

from werkzeug.utils import secure_filename
from datetime import datetime

MAX_IMAGES_PER_SITE = 10
ALLOWED_EXT = {"jpg", "jpeg", "png", "webp"}

def list_site_images(site_id):
    return (
        db.session.query(SiteImage)
        .filter(SiteImage.site_id == site_id)
        .order_by(SiteImage.order)
        .all()
    )

def get_site_image(image_id):
    """Devuelve una imagen por su ID."""
    return db.session.get(SiteImage, image_id)


def site_image_count(site_id):
    return db.session.query(SiteImage).filter(SiteImage.site_id == site_id).count()


def get_site_cover_url(site_id):
    """Devuelve la URL de portada (front_page / is_cover / primera imagen) para un site_id."""
    if site_id is None:
        return None
    res = get_site_cover_url_for_sites([site_id])
    return res.get(site_id)

def get_site_cover_url_for_sites(site_ids):
    if not site_ids:
        return {}
    query = (
        db.session.query(SiteImage.site_id, SiteImage.front_page)
        .filter(SiteImage.site_id.in_(site_ids), SiteImage.front_page != None)
    )
    
    return {row.site_id: row.front_page for row in query}

class DuplicateTitleError(Exception):
    """Se lanzó cuando ya existe una imagen con el mismo título para el sitio."""
    pass

class InvalidImageFormatError(Exception):
    """Se lanzó cuando la extensión/format de archivo no está permitida."""
    pass

def add_site_image(site_id, data: bytes, filename: str, content_type: str, title: str, description: str = None, is_cover: bool = False):
    '''Agrega una imagen a un sitio. verifica tamaño, formato,que poseea titulo, 
    que no exista otra imagen con el mismo título y sube a MinIO.'''
    if not title or not title.strip():
        raise ValueError("El título es un campo obligatorio")

   
    normalized = title.strip().lower()
    existing_image = db.session.query(SiteImage).filter(SiteImage.site_id == site_id).all()
    for img in existing_image:
        if (img.title or "").strip().lower() == normalized:
            
            raise DuplicateTitleError(f"Ya existe una imagen con el título '{title}' para este sitio.")

    if site_image_count(site_id) >= current_app.config.get("MAX_IMAGES_PER_SITE", MAX_IMAGES_PER_SITE):
        raise ValueError("Límite de imágenes alcanzado para este sitio")

    name, ext = os.path.splitext(filename)
    ext = ext.lower().lstrip(".")
    if ext not in ALLOWED_EXT:
       
        raise InvalidImageFormatError(f"Formato no permitido: {ext}. Solo JPG/PNG/WEBP.")

    object_name = f"sites/{site_id}/{uuid4().hex}.{ext}"
    try:
        url = upload_bytes(object_name, data, content_type or "application/octet-stream", filename=filename)    
    except S3Error as e:
        
        if "Connection refused" in str(e):
            current_app.logger.error("Error de conexión con MinIO. Asegúrese de que el servidor MinIO esté en ejecución.")
            raise ValueError("No se pudo conectar al servicio de almacenamiento de imágenes. Por favor, intente más tarde.")
        raise ValueError(f"Error al subir a MinIO: {e}")

    current_count = site_image_count(site_id)
    img = SiteImage(
        site_id=site_id,
        object_name=object_name,
        url=url,
        filename=filename,
        title=title,
        description=description,
        order=current_count,
        is_cover=bool(is_cover),
        front_page=url if is_cover else None,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )

    try:
        if is_cover:
          
            db.session.query(SiteImage).filter(SiteImage.site_id == site_id).update(
                {"is_cover": False, "front_page": None}, synchronize_session=False
            )
        db.session.add(img)
        db.session.commit()
    except Exception:
        db.session.rollback()
        try:
            delete_file(object_name)
        except Exception:
            pass
        raise

    return img


def set_site_cover(site_id, image_id):
    from .site_image import set_cover_for_site
    return set_cover_for_site(site_id, image_id)


def delete_site_image(site_id, image_id):
    img = db.session.query(SiteImage).filter(SiteImage.id == image_id, SiteImage.site_id == site_id).first()
    if not img:
        raise LookupError("Imagen no encontrada")
    if img.is_cover:
        raise ValueError("No se puede eliminar la imagen portada. Cambie la portada antes de eliminar.")

    try:
        delete_file(img.object_name)
    except Exception:
        current_app.logger.warning("No se pudo eliminar el objeto remoto")

    try:
        db.session.delete(img)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return True


def update_site_image(site_id, image_id, title: str, description: str = None):
    img = db.session.query(SiteImage).filter(SiteImage.id == image_id, SiteImage.site_id == site_id).first()
    if not img:
        raise LookupError("Imagen no encontrada")
    if not title or not title.strip():
        raise ValueError("El título (alt) es obligatorio")
    img.title = title
    img.description = description
    img.updated_at = datetime.utcnow()
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return img


def reorder_site_images(site_id: int, ordered_ids: list):
    images = db.session.query(SiteImage).filter(SiteImage.site_id == site_id, SiteImage.id.in_(ordered_ids)).all()
    if len(images) != len(ordered_ids):
        raise ValueError("La lista de IDs para reordenar no es válida para este sitio.")
    try:
        for idx, img_id in enumerate(ordered_ids):
            db.session.query(SiteImage).filter(SiteImage.id == img_id).update({"order_index": idx}, synchronize_session=False)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return True
def get_site_image_urls_for_sites(site_ids):
    """
    Devuelve un diccionario con el id del sitio junto con el listado de urls y titulos del mismo.
    """
    if not site_ids:
        return {}
    rows = (
        db.session.query(SiteImage.site_id, SiteImage.url, SiteImage.title)
        .filter(SiteImage.site_id.in_(site_ids))
        .order_by(SiteImage.site_id, SiteImage.order)
        .all()
    )
    result = {sid: [] for sid in site_ids}
    for site_id, url, title in rows:
        result.setdefault(site_id, []).append({"url": url, "title": title})
    return result


def attach_total_images_to_sites(site_dicts):
    """
    Recibe una lista de dicts (o objetos con atributo 'id') que representan sitios
    y añade/actualiza la clave 'total_images' con la lista de URLs de las imágenes.
    Retorna la lista modificada.
    """
    if not site_dicts:
        return site_dicts

    site_ids = []
    for s in site_dicts:
        sid = s.get("id") if isinstance(s, dict) else getattr(s, "id", None)
        if sid is not None:
            site_ids.append(sid)

    if not site_ids:
        return site_dicts

    images_map = get_site_image_urls_for_sites(site_ids)

    for s in site_dicts:
        sid = s.get("id") if isinstance(s, dict) else getattr(s, "id", None)
        s_total = images_map.get(sid, [])
        if isinstance(s, dict):
            s["total_images"] = s_total
        else:
            try:
                setattr(s, "total_images", s_total)
            except Exception:
                pass

    return site_dicts