from flask import Blueprint, abort, redirect, render_template, request, flash, url_for, session
from src.core.board.feature_flags import FeatureFlags
from src.web.handlers.auth import login_required, check, is_super_admin
from src.core.services.verification_service import UserVerificationService
from src.core import auth

super_admin_bp = Blueprint("super_admin", __name__, url_prefix="/super_admin")

@super_admin_bp.get("/feature_flags")
@login_required
def feature_flags():
    user_email = session.get("user")
    user = auth.find_user(user_email)

    verification_service = UserVerificationService()
    if not verification_service.verify_super_admin(user):
        abort(403)

    feature_flags = FeatureFlags.get_all()
    return render_template("super_admin/feature_flags.html", feature_flags=feature_flags)

@super_admin_bp.post("/feature_flags/toggle/<int:flag_id>")
@login_required
def toggle_feature_flag(flag_id):
    user_email = session.get("user")
    user = auth.find_user(user_email)

    verification_service = UserVerificationService()
    if not verification_service.verify_super_admin(user):
        abort(403)
    flag = FeatureFlags.get_by_id(flag_id)

    message = request.form.get("message", "").strip()
    if message and len(message) > 100:
        flash("El mensaje no puede exceder 100 caracteres.", "error")
        return redirect(url_for("super_admin.feature_flags"))
    
    flag.toggle(user, message if message else None)
    
    status = "activado" if flag.enabled else "desactivado"
    flash(f"Feature flag '{flag.name}' {status} exitosamente.", "success")
    return redirect(url_for("super_admin.feature_flags"))