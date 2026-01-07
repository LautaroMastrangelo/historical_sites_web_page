from src.core.database import db
from src.core.board.issue import Issue
from src.core.board.label import Label
from src.core.board.historical_site import HistoricalSite
from src.core.board.feature_flags import FeatureFlags
from src.core.board.historial_sitios import HistoricalSiteAudit, AuditActionType
from geoalchemy2.elements import WKTElement
from geoalchemy2 import elements as geoelements, functions as geofunctions, Geography
from datetime import datetime, date
from src.core.board.review import Review, ReviewStatus
from src.core.tag import Tag
from src.core.images.minio_clients import add_image_to_site as add_site_image, list_site_images, count_images_for_site as site_image_count
from src.core import board

def get_site_by_id(site_id):
    """
    Busca un sitio histórico por su ID.
    """
    return db.session.query(HistoricalSite).get(site_id)

def list_issues():
    """
    Obtiene todos los reportes/issues registrados en el sistema.
    """
    issues = db.session.query(Issue).all()
    return [issue.to_dict() for issue in issues]

def create_issue(**kwargs):
    """
    Crea un nuevo reporte/issue con ubicación geográfica.
    """
    email = kwargs.get("email")
    title = kwargs.get("title")
    description = kwargs.get("description")
    lat = kwargs.get("lat")
    lon = kwargs.get("lon")
    point = WKTElement(f"POINT({lon} {lat})", srid=4326)
    issue = Issue(email=email, title=title, description=description, location=point)
    db.session.add(issue)
    db.session.commit()
    return issue

def list_historical_sites(
    only_visible: bool = False, page: int = 1, per_page: int = 25
):
    """
    Obtiene sitios históricos con paginación manual.
    """
    q = db.session.query(HistoricalSite)
    if only_visible:
        q = q.filter(HistoricalSite.visible == True)

    total = q.count()
    if page < 1:
        page = 1
    if per_page < 1:
        per_page = 25

    offset = (page - 1) * per_page
    items = q.order_by(HistoricalSite.id).offset(offset).limit(per_page).all()
    return [site.to_dict() for site in items], total

def create_historical_site(**kwargs):
    """
    Crea un nuevo sitio histórico con validación de campos obligatorios.
    """
    name = kwargs.get("name")
    brief_description = kwargs.get("brief_description")
    full_description = kwargs.get("full_description")
    city = kwargs.get("city")
    province = kwargs.get("province")
    lat = kwargs.get("lat")
    lon = kwargs.get("lon")
    state_of_conservation = kwargs.get("state_of_conservation")
    year_of_inauguration = kwargs.get("year_of_inauguration")
    category = kwargs.get("category")
    visible = kwargs.get("visible", True)

    required = {
        "name": name,
        "brief_description": brief_description,
        "full_description": full_description,
        "city": city,
        "province": province,
        "state_of_conservation": state_of_conservation,
        "year_of_inauguration": year_of_inauguration,
        "lat": lat,
        "lon": lon,
    }

    missing = [k for k, v in required.items() if v is None]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")

    try:
        yoi = int(year_of_inauguration)
    except Exception:
        raise ValueError("year_of_inauguration must be an integer")

    registration_date = kwargs.get("registration_date")
    if registration_date:
        if isinstance(registration_date, str):
            registration_date = date.fromisoformat(registration_date)
        elif isinstance(registration_date, datetime):
            registration_date = registration_date.date()
    else:
        registration_date = date.today()

    point = WKTElement(f"POINT({lon} {lat})", srid=4326)

    site = HistoricalSite(
        name=name,
        brief_description=brief_description,
        full_description=full_description,
        city=city,
        province=province,
        geographic_location=point,
        state_of_conservation=state_of_conservation,
        year_of_inauguration=yoi,
        category=category,
        registration_date=registration_date,
        visible=visible,
        rating=0.0,
        visits=0,
    )
    db.session.add(site)
    db.session.commit()
    return site

def assign_user(issue, user):
    """
    Asigna un usuario a un issue específico.
    """
    issue.user = user
    db.session.commit()

    return issue

def create_label(name, color):
    """
    Crea una nueva etiqueta/label para categorizar issues.
    """
    label = Label(name=name, color=color)
    db.session.add(label)
    db.session.commit()
    return label

def assign_labels(issue, labels):
    """
    Asigna múltiples etiquetas a un issue.
    """
    issue.labels = labels
    db.session.commit()

    return issue

def delete_historical_site(site_id):
    """
    Elimina un sitio histórico de la base de datos por su ID.
    """
    site = db.session.query(HistoricalSite).get(site_id)
    if not site:
        raise ValueError("Sitio no encontrado")
    db.session.delete(site)
    db.session.commit()
    return True

def update_historical_site(site_id, **kwargs):
    """
    Actualiza un sitio histórico existente con validación de campos obligatorios.
    """
    site = db.session.query(HistoricalSite).get(site_id)
    if not site:
        raise ValueError("Sitio no encontrado")

    updatable = [
        "name",
        "brief_description",
        "full_description",
        "city",
        "province",
        "state_of_conservation",
        "year_of_inauguration",
        "category",
        "visible",
        "rating",
    ]

    for k in updatable:
        if k in kwargs:

            if k == "visible":
                site.visible = bool(kwargs.get("visible"))
            else:
                setattr(site, k, kwargs[k])

    lat = kwargs.get("lat")
    lon = kwargs.get("lon")
    if lat is not None and lon is not None:
        try:
            lat_f = float(lat)
            lon_f = float(lon)
            site.geographic_location = WKTElement(f"POINT({lon_f} {lat_f})", srid=4326)
        except Exception:
            raise ValueError("Coordenadas inválidas")

    if "year_of_inauguration" in kwargs:
        try:
            site.year_of_inauguration = int(kwargs.get("year_of_inauguration"))
        except Exception:
            raise ValueError("Año de inauguración inválido")

    if "rating" in kwargs:
        try:
            rating_val = float(kwargs.get("rating"))
            if rating_val < 0.0 or rating_val > 5.0:
                raise ValueError("El rating debe estar entre 0.0 y 5.0")
            site.rating = rating_val
        except (ValueError, TypeError):
            raise ValueError("Rating inválido. Debe ser un número entre 0.0 y 5.0")

    required = [
        site.name,
        site.brief_description,
        site.full_description,
        site.city,
        site.province,
        site.state_of_conservation,
        site.year_of_inauguration,
        site.geographic_location,
    ]
    if any(r is None or (isinstance(r, str) and r.strip() == "") for r in required):
        raise ValueError("Faltan campos obligatorios después de la edición")

    db.session.add(site)
    db.session.commit()
    return site

def assign_tags_to_site(site, tags):
    """
    Asigna múltiples tags/etiquetas a un sitio histórico.
    """
    site.tags = tags
    db.session.commit()
    return site

def list_all_provinces():
    """
    Obtiene todas las provincias únicas de los sitios históricos registrados.
    """
    provinces = db.session.query(HistoricalSite.province).distinct().all()
    return [p[0] for p in provinces if p[0]]

def get_tags_by_site_id(site_id):
    """
    Obtiene todos los tags asociados a un sitio histórico específico.
    """
    from src.core.tag.tag import Tag
    from src.core.board.historical_site import HistoricalSite

    site = db.session.query(HistoricalSite).get(site_id)
    if site:
        return [{"id": t.id, "name": t.name} for t in site.tags]
    return []

def create_feature_flag(name, description):
    from src.core.board.feature_flags import FeatureFlags
    flag = FeatureFlags(name=name, description=description)
    db.session.add(flag)
    db.session.commit()
    return flag

def create_review(**kwargs):
    user_id = kwargs.get("user_id")
    site_id = kwargs.get("site_id")
    rating = kwargs.get("rating")
    content = kwargs.get("content")
    status = kwargs.get("status", "pending")
    
    review = Review(
        user_id=user_id,
        site_id=site_id,
        rating=rating,
        content=content,
        status=status
    )
    db.session.add(review)
    db.session.commit()
    return review

def get_reviews():
    reviews = db.session.query(Review).all()
    return [review.to_dict() for review in reviews]

def list_approved_reviews_for_site(site_id):
    from src.core.board.review import ReviewStatus
    reviews = db.session.query(Review).filter_by(site_id=site_id, status=ReviewStatus.APROBADA).all()
    return [review.to_dict() for review in reviews]

def get_review_by_id(review_id):
    review = db.session.query(Review).get(review_id)
    return review

def reject_review(review, reason):
    review.status = ReviewStatus.RECHAZADA
    review.rejection_message = reason
    review.moderated_at = datetime.now()
    db.session.commit()

def change_review_status(review,new_status: ReviewStatus):
        review.status = new_status
        review.moderated_at = datetime.now()
        db.session.commit()

def eliminate_review(review_id):
    review = db.session.query(Review).get(review_id)
    if not review:
        raise ValueError("Reseña no encontrada")
    db.session.delete(review)
    db.session.commit()
    return True

def get_reviews_by_user_id(user_id):
    """
    Obtiene todas las reseñas escritas por un usuario específico.
    """
    reviews = db.session.query(Review).filter_by(user_id=user_id).all()
    total = len(reviews)
    return [review.to_dict() for review in reviews], total