from src.core.database import db
from src.core.tag.tag import Tag
import re
import unicodedata


def find_tag_by_id(id):
    """
    Busca una etiqueta por su ID único.
    """
    return db.session.query(Tag).filter_by(id=id).first()


def find_tag(name):
    """
    Busca una etiqueta por su nombre exacto.
    """
    return db.session.query(Tag).filter_by(name=name).first()


def create_tag(name):
    """
    Crea una nueva etiqueta con slug generado automáticamente.
    """
    slug = generate_slug(name)
    if find_slug(slug):
        return None
    tag = Tag(name=name, slug=slug)
    db.session.add(tag)
    db.session.commit()
    return tag


def list_tags():
    """
    Obtiene todas las etiquetas registradas en el sistema.
    """
    return db.session.query(Tag).all()


def update_tag(tag, new_name):
    """
    Actualiza el nombre de una etiqueta existente con validación.
    """
    if not validate_name(new_name):
        return None
    new_slug = generate_slug(new_name)
    existing = (
        db.session.query(Tag).filter(Tag.slug == new_slug, Tag.id != tag.id).first()
    )
    if existing:
        return None
    tag.name = new_name
    tag.slug = new_slug
    db.session.commit()
    return tag


def delete_tag(tag):
    """
    Elimina una etiqueta del sistema si no está siendo utilizada.
    """
    if is_used(tag):
        return False
    db.session.delete(tag)
    db.session.commit()
    return True


def validate_name(name):
    """
    Valida que el nombre de una etiqueta cumpla con los requisitos.
    """
    if not name or not (3 <= len(name) <= 50):
        return None
    return name


def remove_accents(texto):
    """
    Elimina los acentos y caracteres diacríticos de un texto.
    """
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join([c for c in nfkd if not unicodedata.combining(c)])


def generate_slug(name):
    """
    Genera un slug URL-amigable a partir del nombre de una etiqueta.
    """
    slug = name.strip().lower()
    slug = re.sub(r"\s+", "-", slug)
    slug = remove_accents(slug)
    return slug


def is_used(tag):
    """
    Verifica si una etiqueta está siendo utilizada por algún sitio histórico.
    """
    return bool(tag.sites and len(tag.sites) > 0)


def find_slug(slug):
    """
    Busca una etiqueta por su slug único.
    """
    return db.session.query(Tag).filter_by(slug=slug).first()


def validate_slug(slug):
    """
    Valida que un slug no exista ya en la base de datos.
    """
    if find_slug(slug):
        return None
    return slug


def search_tags(search="", order_by="name", order_dir="asc", page=1, per_page=25):
    """
    Busca etiquetas con filtro de texto y paginación manual.
    """
    query = db.session.query(Tag)
    if search:
        query = query.filter(Tag.name.ilike(f"%{search}%"))
    if order_by == "name":
        order_column = Tag.name
    else:
        order_column = Tag.inserted_at
    if order_dir == "desc":
        order_column = order_column.desc()
    query = query.order_by(order_column)
    total = query.count()
    tags = query.offset((page - 1) * per_page).limit(per_page).all()
    return tags, total
