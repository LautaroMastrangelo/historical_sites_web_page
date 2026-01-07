from flask import Blueprint, render_template

error_bp = Blueprint('error', __name__)

@error_bp.app_errorhandler(401)
def error401(error):
    return render_template("errors/error401.html"), 401

@error_bp.app_errorhandler(404)
def error404(error):
    return render_template("errors/error404.html"), 404

@error_bp.app_errorhandler(403)
def error403(error):
    return render_template("errors/error403.html"), 403

@error_bp.app_errorhandler(500)
def error500(error):
    return render_template("errors/error500.html"), 500