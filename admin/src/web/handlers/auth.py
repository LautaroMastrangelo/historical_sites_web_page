from flask import redirect, url_for, flash, abort
from functools import wraps
from flask import session
from src.core import auth


def is_authenticated():
    return session.get("user") is not None


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_authenticated():
            flash("Necesitas iniciar sesión para acceder a esta página.", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)

    return decorated_function

def is_super_admin():
    if not is_authenticated():
        return False
    user_email = session.get("user")
    user = auth.find_user(user_email)
    if user and user.is_super_admin:
        return True
    return False

def is_admin():
    if not is_authenticated():
        return False
    user_email = session.get("user")
    user = auth.find_user(user_email)
    if user and user.is_admin():
        return True
    return False


def check_permission(permission):
    user_email = session.get("user")
    user = auth.find_user(user_email)

    if user is None:
        return False

    if user.is_super_admin:
        return True

    permissions = auth.permissions(user)
    return permission in permissions


def check(permission):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not check_permission(permission):
                flash("No tienes permiso para acceder a esta página.", "error")
                return redirect(url_for("home.home"))
            return f(*args, **kwargs)

        return decorated_function

    return decorator