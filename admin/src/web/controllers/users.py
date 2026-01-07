from src.web.handlers.auth import login_required, check
from src.core import auth
from flask import Blueprint, flash, render_template, request
from flask import redirect, url_for, session
from src.core.services.verification_service import AuthVerificationService


users_bp = Blueprint("users", __name__, url_prefix="/usuarios")


@users_bp.get("/")
@login_required
@check("user_index")
def index():
    page = request.args.get("page", 1, type=int)
    email_search = request.args.get("email", "").strip()
    active_filter = request.args.get("active", "")
    role_filter = request.args.get("role", "")
    sort_by = request.args.get("sort", "inserted_at")
    sort_order = request.args.get("order", "desc")

    users_pagination = auth.search_users(
        page=page,
        per_page=25,
        email=email_search,
        active=active_filter,
        role=role_filter,
        sort_by=sort_by,
        sort_order=sort_order,
    )

    return render_template(
        "users/index.html",
        users_pagination=users_pagination,
        email_search=email_search,
        active_filter=active_filter,
        role_filter=role_filter,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@users_bp.get("/add")
@login_required
@check("user_new")
def add():
    return render_template("users/add.html")


@users_bp.post("/create")
@login_required
@check("user_create")
def create_user():
    email = request.form.get("email")
    password = request.form.get("password")
    confirm_password = request.form.get("confirm_password")
    name = request.form.get("name")
    last_name = request.form.get("last_name")
    role = request.form.get("role")

    auth_verification_service = AuthVerificationService()
    validation_result =auth_verification_service.validate_registration_data(
            email, name, last_name, password, confirm_password)
    if not validation_result["valid"]:
        flash(validation_result["message"], "error")
        return redirect(url_for("auth.show_register"))

    auth.create_user(
        email=email,
        password=password,
        name=name,
        last_name=last_name,
        role=role,
    )
    flash("Usuario creado con éxito", "success")
    return redirect(url_for("users.index"))


@users_bp.get("/edit/<int:user_id>")
@login_required
@check("user_edit")
def edit(user_id):
    user = auth.find_user_by_id(user_id)
    if not user:
        flash("Usuario no encontrado", "error")
        return redirect(url_for("users.index"))

    current_user_email = session.get("user")
    is_own_profile = user.email == current_user_email

    return render_template("users/edit.html", user=user, is_own_profile=is_own_profile)


@users_bp.post("/update/<int:user_id>")
@login_required
@check("user_update")
def update(user_id):
    user = auth.find_user_by_id(user_id)
    if not user:
        flash("Usuario no encontrado", "error")
        return redirect(url_for("users.index"))

    email = request.form.get("email")
    name = request.form.get("name")
    last_name = request.form.get("last_name")
    role = request.form.get("role")
    password = request.form.get("password")
    confirm_password = request.form.get("confirm_password")

    if not email or not name or not last_name or not role:
        flash("Debes completar todos los campos", "error")
        return redirect(url_for("users.edit", user_id=user_id))

    if email != user.email and auth.find_user(email):
        flash("El email ya está en uso", "error")
        return redirect(url_for("users.edit", user_id=user_id))

    current_user_email = session.get("user")
    is_own_profile = user.email == current_user_email
    if is_own_profile:
        if user.role.value != role:
            flash("No puedes cambiar tu propio rol", "error")
            return redirect(url_for("users.edit", user_id=user_id))

    if password or confirm_password:
        if not password or not confirm_password:
            flash("Debes completar ambos campos de contraseña", "error")
            return redirect(url_for("users.edit", user_id=user_id))

        if password != confirm_password:
            flash("Las contraseñas no coinciden", "error")
            return redirect(url_for("users.edit", user_id=user_id))

        if len(password) < 8:
            flash("La contraseña debe tener al menos 8 caracteres", "error")
            return redirect(url_for("users.edit", user_id=user_id))

    changes_made = False

    if (
        user.email != email
        or user.name != name
        or user.last_name != last_name
        or user.role.value != role
    ):
        changes_made = True

    if password:
        changes_made = True

    if not changes_made:
        flash("No se realizaron cambios", "info")
        return redirect(url_for("users.index"))

    user.email = email
    user.name = name
    user.last_name = last_name

    from src.core.auth.user import UserRole

    user.role = UserRole(role)

    if password:
        from src.core.bcrypt import bcrypt

        if bcrypt.check_password_hash(user.password, password):
            flash("La nueva contraseña no puede ser igual a la anterior", "error")
            return redirect(url_for("users.edit", user_id=user_id))

        hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")
        user.password = hashed_password

    auth.update_user(user)

    if is_own_profile and user.email != current_user_email:
        session["user"] = user.email

    flash("Usuario actualizado con éxito", "success")

    return redirect(url_for("users.index"))


@users_bp.post("/delete/<int:user_id>")
@login_required
@check("user_delete")
def delete(user_id):
    user = auth.find_user_by_id(user_id)
    if not user:
        flash("Usuario no encontrado", "error")
        return redirect(url_for("users.index"))

    from flask import session

    current_user_email = session.get("user")
    if user.email == current_user_email:
        flash("No puedes eliminarte a ti mismo", "error")
        return redirect(url_for("users.index"))

    try:
        auth.delete_user(user)
        flash(f"Usuario {user.email} eliminado con éxito", "success")
    except Exception as e:
        flash("Error al eliminar usuario. Puede tener datos asociados.", "error")

    return redirect(url_for("users.index"))


@users_bp.post("/block/<int:user_id>")
@login_required
@check("user_update")
def block_user(user_id):
    user = auth.find_user_by_id(user_id)
    if not user:
        flash("Usuario no encontrado", "error")
        return redirect(url_for("users.index"))

    if auth.block_user(user):
        flash(f"Usuario {user.email} bloqueado con éxito", "success")
    else:
        flash("No se puede bloquear un usuario administrador", "error")

    return redirect(url_for("users.index"))


@users_bp.post("/unblock/<int:user_id>")
@login_required
@check("user_update")
def unblock_user(user_id):
    user = auth.find_user_by_id(user_id)
    if not user:
        flash("Usuario no encontrado", "error")
        return redirect(url_for("users.index"))

    auth.unblock_user(user)
    flash(f"Usuario {user.email} desbloqueado con éxito", "success")

    return redirect(url_for("users.index"))
