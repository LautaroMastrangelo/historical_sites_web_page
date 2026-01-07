import uuid
import os
import logging
from io import BytesIO
from datetime import timedelta, datetime
from minio import Minio
from minio.error import S3Error

from src.core.database import db
from src.core.images.site_image import SiteImage
import src.core.images.minio_clients as minio_client
from flask import current_app


_logger = logging.getLogger(__name__)


ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_FILE_SIZE_MB = 5
MAX_IMAGES_PER_SITE = 10



def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def count_images_for_site(site_id: int) -> int:
    return db.session.query(SiteImage).filter_by(site_id=site_id).count()


"""subir imagen"""
def add_image_to_site(site_id: int, file, title: str, description: str = "", is_cover: bool = False):
    if not file:
        raise ValueError("No se proporcionó ningún archivo")

    filename = file.filename
    if not allowed_file(filename):
        raise ValueError("Formato no permitido. Solo JPG, PNG o WEBP")

    current_count = count_images_for_site(site_id)
    if current_count >= MAX_IMAGES_PER_SITE:
        raise ValueError("Se alcanzó el límite de 10 imágenes por sitio")

    file.seek(0, os.SEEK_END)
    size_mb = file.tell() / (1024 * 1024)
    file.seek(0)
    if size_mb > MAX_FILE_SIZE_MB:
        raise ValueError("El archivo supera el tamaño máximo permitido de 5 MB")

    ext = filename.rsplit(".", 1)[1].lower()
    object_name = f"sites/{site_id}/{uuid.uuid4().hex}.{ext}"

    minio_client.upload_file(file, object_name)
    url = minio_client.get_public_url(object_name)

    image = SiteImage(
        site_id=site_id,
        object_name=object_name,
        url=url,
        filename=filename,
        title=title,
        description=description,
        is_cover=is_cover,
        front_page=(url if is_cover else None),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )

    if is_cover:
       
        db.session.query(SiteImage).filter_by(site_id=site_id, is_cover=True).update({"is_cover": False})
        db.session.query(SiteImage).filter_by(site_id=site_id).update({"front_page": None})

    db.session.add(image)
    db.session.commit()

    return image


""" Obtener todas las imágenes de un sitio"""
def list_site_images(site_id: int):
    return (
        db.session.query(SiteImage)
        .filter_by(site_id=site_id)
        .order_by(SiteImage.order)
        .all()
    )


"""Eliminar imagen"""
def delete_site_image(image_id: int):
    image = db.session.get(SiteImage, image_id)
    if not image:
        raise ValueError("Imagen no encontrada")

    if image.is_cover:
        raise ValueError("No se puede eliminar la imagen de portada. Cambie la portada antes de eliminarla.")

    minio_client.delete_file(image.object_name)
    db.session.delete(image)
    db.session.commit()


"""Cambiar portada"""
def set_cover_image(image_id: int):
    image = db.session.get(SiteImage, image_id)
    if not image:
        raise ValueError("Imagen no encontrada")

    db.session.query(SiteImage).filter_by(site_id=image.site_id, is_cover=True).update({"is_cover": False})
    image.is_cover = True
    image.updated_at = datetime.utcnow()
    db.session.commit()

    return image


def ensure_bucket(bucket_name: "MINIO_BUCKET"):
    client = current_app.storage
    if client is None:
        raise RuntimeError("MinIO client no inicializado. ¿Se llamó a storage.init_app(app)?")
    try:
        if not client.bucket_exists(bucket_name):
            client.make_bucket(bucket_name)
    except S3Error:
        _logger.exception("Error comprobando/creando bucket %s", bucket_name)
        raise


def upload_bytes(object_name: str, data: bytes, content_type: str = "application/octet-stream", filename: str = None):
    """
    Sube bytes y devuelve una URL pública o presigned URL.
    """
    client = current_app.storage
    bucket_name = current_app.config["MINIO_BUCKET"]

    if client is None:
        raise RuntimeError("MinIO client no inicializado.")
    ensure_bucket(bucket_name)
    stream = BytesIO(data)
    
    metadata = {}
    if filename:
        
        ascii_filename = filename.encode('ascii', 'ignore').decode('ascii')
        metadata["x-amz-meta-original-filename"] = ascii_filename

    try:
        client.put_object(
            bucket_name,
            object_name,
            stream,
            length=len(data),
            content_type=content_type,
            metadata=metadata
        )
    except S3Error as e:
        _logger.error("Error al subir objeto %s a bucket %s: %s", object_name, bucket_name, e)
        raise S3Error(f"No se pudo conectar con MinIO en {current_app.config.get('MINIO_ENDPOINT')}. Verifique la configuración.")

   
    
    public_url_base = current_app.config.get("MINIO_PUBLIC_URL")
    if public_url_base:
        return f"{public_url_base.rstrip('/')}/{bucket_name}/{object_name.lstrip('/')}"

   
    _logger.warning("MINIO_PUBLIC_URL no está configurada. Usando URL presignada como fallback.")
    return client.presigned_get_object(bucket_name, object_name, expires=timedelta(days=7))


def upload_file(file_storage, object_name: str, filename: str = None):
    """
    Conveniencia para subir un werkzeug FileStorage (request.files['...']).
    Lee el contenido y delega en upload_bytes.
    """
    try:
        data = file_storage.read()
    except Exception:
        data = file_storage
    content_type = getattr(file_storage, "content_type", "application/octet-stream")
    return upload_bytes(object_name, data, content_type, filename=filename)


def get_public_url(object_name: str):
    """
    Devuelve URL pública para un objeto ya subido.
    """
    client = current_app.storage
    bucket_name = current_app.config["MINIO_BUCKET"]
    if client is None:
        raise RuntimeError("MinIO client no inicializado.")
    
    
    public_url_base = current_app.config.get("MINIO_PUBLIC_URL")
    if public_url_base:
        return f"{public_url_base.rstrip('/')}/{bucket_name}/{object_name.lstrip('/')}"

    
    _logger.warning("MINIO_PUBLIC_URL no está configurada. Usando URL presignada como fallback.")
    return client.presigned_get_object(bucket_name, object_name, expires=timedelta(days=7))
    

def delete_file(object_name: str):
    """
    Elimina objeto del bucket. Devuelve True si ok.
    """
    client = current_app.storage
    bucket_name = current_app.config["MINIO_BUCKET"]
    if client is None:
        _logger.warning("MinIO client no inicializado; skip delete %s", object_name)
        return False
    try:
        client.remove_object(bucket_name, object_name)
        return True
    except Exception:
        _logger.exception("Error eliminando objeto %s", object_name)
        return False
