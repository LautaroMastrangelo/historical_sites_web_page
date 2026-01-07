from flask import Blueprint, render_template
from flask import request, flash, redirect, url_for, session
from src.web.handlers.auth import is_authenticated
from src.core import auth
from src.core.services.verification_service import AuthVerificationService, UserVerificationService


bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.get("/login")
def login():
    if is_authenticated():
        flash("Ya has iniciado sesión", "info")
        return redirect(url_for("home.home"))
    return render_template("auth/login.html")


@bp.post("/authenticate")
def authenticate():
    params = request.form
    email = params["email"]
    password = params["password"]

    user_verification_service = UserVerificationService()
    user = auth.find_user(email)

    if not user_verification_service.verify_user_exist(user):
        flash("Usuario o contraseña incorrectos", "error")
        return redirect(url_for("auth.login"))
    
    if not user_verification_service.verify_user_active(user):
        flash("Tu cuenta ha sido bloqueada. Contacta al administrador.", "error")
        return redirect(url_for("auth.login"))

    if not user_verification_service.verify_credentials(email, password):
        flash("Usuario o contraseña incorrectos", "error")
        return redirect(url_for("auth.login"))

    session.permanent = True
    session["user"] = user.email
    flash("Inicio de sesión exitoso", "success")
    return redirect(url_for("home.home"))


@bp.get("/logout")
def logout():
    if session.get("user"):
        session.pop("user")
        session.clear()
        flash("Cierre de sesión exitoso", "success")
    else:
        flash("No has iniciado sesión", "error")
    return redirect(url_for("auth.login"))


@bp.get("/register")
def show_register():
    if is_authenticated():
        flash("Ya has iniciado sesión", "info")
        return redirect(url_for("home.home"))
    return render_template("auth/register.html")


@bp.post("/register")
def register():
    params = request.form
    email = params.get("email")
    name = params.get("name")
    last_name = params.get("last_name")
    password = params.get("password")
    confirm_password = params.get("confirm_password")

    auth_verification_service = AuthVerificationService()
    validation_result = auth_verification_service.validate_registration_data(
        email, name, last_name, password, confirm_password)
    if not validation_result["valid"]:
        flash(validation_result["message"], "error")
        return redirect(url_for("auth.show_register"))
    user = auth.create_user(
        email=email, password=password, name=name, last_name=last_name, role="STANDARD"
    )

    session.clear()
    session["user"] = user.email
    flash("Registro exitoso", "success")
    return redirect(url_for("home.home"))
