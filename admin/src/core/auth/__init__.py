from flask import session
from src.core.database import db
from src.core.auth.user import User
from src.core.bcrypt import bcrypt

PERMISSONS = {
    "EDITOR": [
        "editor"
        "tag_index",
        "tag_new",
        "tag_create",
        "tag_edit",
        "tag_update",
        "tag_delete",
        "issue_index",
        "issue_new",
        "site_edit",
        "issue_create",
        "issue_edit",
        "issue_update",
        "sitio_export",
        "site_index",
        "site_delete",
    ],
    "STANDARD": [
        "site_index",
    ],
    "ADMIN": [
        "editor",
        "admin",
        "issue_index",
        "issue_new",
        "issue_create",
        "issue_edit",
        "issue_update",
        "issue_delete",
        "user_index",
        "user_new",
        "user_create",
        "user_edit",
        "user_update",
        "user_delete",
        "site_edit",
        "tag_index",
        "tag_new",
        "tag_create",
        "tag_edit",
        "tag_update",
        "tag_delete",
        "sitio_export",
        "site_index",
        "site_delete",
    ],
}


def permissions(user):
    """
    Obtiene los permisos asociados al rol del usuario.
    """
    return PERMISSONS[user.role.value]


def list_users():
    """
    Obtiene todos los usuarios registrados en el sistema.
    """
    return db.session.query(User).all()


def find_user(email):
    """
    Busca un usuario por su dirección de email.
    """
    return db.session.query(User).filter_by(email=email).first()


def find_user_by_id(user_id):
    """
    Busca un usuario por su ID único.
    """
    return db.session.query(User).filter_by(id=user_id).first()


def check_user(email, password):
    """
    Valida las credenciales de un usuario y verifica que esté activo.
    """
    user = find_user(email)
    if user and bcrypt.check_password_hash(user.password, password):
        if not user.activo:
            return None  # Usuario bloqueado
        return user
    return None


def update_user(user):
    """
    Guarda los cambios realizados a un usuario en la base de datos.
    """
    db.session.commit()
    return user


def create_user(google=False, **kwargs):
    """
    Crea un nuevo usuario en el sistema con hash de contraseña.
    """
    from src.core.auth.user import UserRole

    if not google:
        hashed_password = bcrypt.generate_password_hash(kwargs["password"]).decode("utf-8")
        kwargs["password"] = hashed_password

    if "role" in kwargs:
        kwargs["role"] = UserRole(kwargs["role"])

    user = User(**kwargs)
    db.session.add(user)
    db.session.commit()
    return user


def delete_user(user):
    """
    Elimina un usuario del sistema de forma permanente.
    """
    db.session.delete(user)
    db.session.commit()


def block_user(user):
    """
    Bloquea un usuario impidiendo su acceso al sistema.
    Los usuarios con rol ADMIN no pueden ser bloqueados.
    """
    from src.core.auth.user import UserRole

    if user.is_super_admin:
        return False

    if user.role == UserRole.ADMIN:
        return False

    user.activo = False
    db.session.commit()
    return True


def unblock_user(user):
    """
    Desbloquea un usuario permitiendo su acceso al sistema.
    """
    user.activo = True
    db.session.commit()
    return True


def filter_role(query, role):
    """
    Aplica filtro de rol a una consulta de usuarios.
    """
    from src.core.auth.user import UserRole

    if role == "SUPER_ADMIN":
        query = query.filter(User.is_super_admin == True)
    elif role and role in [r.value for r in UserRole]:
        query = query.filter(User.role == UserRole(role))
        query = query.filter(User.is_super_admin == False)

    return query


def filter_email(query, email):
    """
    Aplica filtro de búsqueda por email a una consulta de usuarios.
    """
    if email:
        query = query.filter(User.email.ilike(f"%{email}%"))
    return query


def filter_active(query, active):
    """
    Aplica filtro de estado activo a una consulta de usuarios.
    """
    if active == "true":
        query = query.filter(User.activo == True)
    elif active == "false":
        query = query.filter(User.activo == False)
    return query


def search_users(
    page=1,
    per_page=25,
    email="",
    active="",
    role="",
    sort_by="inserted_at",
    sort_order="desc",
):
    """
    Busca usuarios con filtros y paginación personalizada para flask_sqlalchemy_lite.
    """
    query = db.session.query(User)

    query = filter_email(query, email)

    query = filter_active(query, active)

    query = filter_role(query, role)

    if sort_by == "inserted_at":
        if sort_order == "asc":
            query = query.order_by(User.inserted_at.asc())
        else:
            query = query.order_by(User.inserted_at.desc())
    elif sort_by == "email":
        if sort_order == "asc":
            query = query.order_by(User.email.asc())
        else:
            query = query.order_by(User.email.desc())
    elif sort_by == "name":
        if sort_order == "asc":
            query = query.order_by(User.name.asc())
        else:
            query = query.order_by(User.name.desc())

    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()

    class Pagination:
        """
        Clase de paginación personalizada compatible con flask_sqlalchemy_lite.
        Emula el comportamiento de Flask-SQLAlchemy para mantener compatibilidad.
        """

        def __init__(self, page, per_page, total, items):
            self.page = page
            self.per_page = per_page
            self.total = total
            self.items = items
            self.pages = (total + per_page - 1) // per_page
            self.has_prev = page > 1
            self.has_next = page < self.pages
            self.prev_num = page - 1 if self.has_prev else None
            self.next_num = page + 1 if self.has_next else None

        def iter_pages(
            self, left_edge=2, left_current=2, right_current=3, right_edge=2
        ):
            """
            Genera los números de página para mostrar en la interfaz de paginación.
            """
            last = self.pages
            for num in range(1, last + 1):
                if (
                    num <= left_edge
                    or (self.page - left_current - 1 < num < self.page + right_current)
                    or num > last - right_edge
                ):
                    yield num

    return Pagination(page, per_page, total, items)
