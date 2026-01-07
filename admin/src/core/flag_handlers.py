from flask import jsonify, redirect, render_template, request, url_for, flash

"""
Dic que mapea funciones segun el nombre de la flag
Importante mantener los nombres consistentes (al final del archivo)
"""
FLAG_HANDLERS = {}

def handle_admin_maintenance_mode(message):
    """Handler para mantenimiento general, bloquea todo menos rutas exentas en el middleware"""

    if request.path.startswith("/auth/login"):
        flash(f"⚠️{message}.", "warning")
        return None
    return render_template("flags/maintenance_admin.html", message=message)

from flask import jsonify, request

def handle_portal_maintenance_mode(message):
    """
    Devuelve una respuesta clara de mantenimiento para rutas /api.
    Requiere ser llamada desde un middleware o decorator.
    """
    if "/api" in request.path and not "/tags" in request.path and not "/auth" in request.path:
        payload = {
            "error": "feature_disabled",
            "error_code": "MAINTENANCE",
            "maintenance": True,
            "message": message,
            "path": request.path,
        }
        return jsonify(payload), 503
    return None 

def handle_reviews_disabled(message):
    if "/review" in request.path and request.method == "POST":
        return jsonify({
            "error": "feature_disabled",
            "error_code": "REVIEWS_DISABLED",
            "message": message
        }), 503
    return None


FLAG_HANDLERS = {
    "admin_maintenance_mode": handle_admin_maintenance_mode,
    "portal_maintenance_mode": handle_portal_maintenance_mode,
    "reviews_disabled": handle_reviews_disabled,  
}