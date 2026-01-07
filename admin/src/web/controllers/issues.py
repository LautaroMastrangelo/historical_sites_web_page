from flask import Blueprint, redirect, render_template, request, flash, url_for, session
from src.web.handlers.auth import login_required, check
from src.core import board
from src.core import auth


issues_bp = Blueprint("issues", __name__, url_prefix="/tareas")


@issues_bp.get("/")
@login_required
@check("issue_index")
def index():
    issues = board.list_issues()
    return render_template("issues/index.html", issues=issues)


@issues_bp.get("/add")
@login_required
@check("issue_new")
def add():
    return render_template("issues/add.html")


@issues_bp.post("/create")
@login_required
@check("issue_create")
def create_issue():
    user_email = session.get("user")
    title = request.form.get("title")
    description = request.form.get("description")
    lat = request.form.get("lat")
    lon = request.form.get("lon")

    if not title or not lat or not lon:
        flash("Los campos (título, latitud, longitud) son obligatorios", "error")
        return redirect(url_for("issues.add"))

    issue = board.create_issue(
        email=user_email, title=title, description=description, lat=lat, lon=lon
    )
    board.assign_user(issue, auth.find_user(user_email))
    flash("Tarea creada con éxito", "success")
    return redirect(url_for("issues.index"))
