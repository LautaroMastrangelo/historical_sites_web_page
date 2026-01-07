from flask import Blueprint, render_template, request, flash, redirect, url_for
from src.core import tag
from src.web.handlers.auth import check

tags_bp = Blueprint("tags", __name__, url_prefix="/etiquetas")

@tags_bp.get("/")
@check("tag_index")
def index():
    search = request.args.get("search", "")
    order_by = request.args.get("order_by", "name")
    order_dir = request.args.get("order_dir", "asc")
    page = int(request.args.get("page", 1))
    per_page = 25
    tags = tag.list_tags()
    tags, total = tag.search_tags(search, order_by, order_dir, page, per_page)
    return render_template(
        "tags/index.html",
        tags=tags,
        search=search,
        order_by=order_by,
        order_dir=order_dir,
        page=page,
        total=total,
        per_page=per_page
    )

@tags_bp.get("/add")
@check("tag_new")
def add():
    return render_template("tags/add.html")

@tags_bp.post("/update")
@check("tag_edit")
def update_tag():
    tag_id = request.form.get("id")
    new_name = request.form.get("name")
    existing_tag = tag.find_tag_by_id(tag_id)
    if tag.validate_name(new_name) is None:
        flash("El nombre de la etiqueta debe tener entre 3 y 50 caracteres", "error")
        return redirect(url_for("tags.index"))
    if existing_tag.name == new_name:
        flash("El nombre de la etiqueta debería ser distinto a la original", "info")
        return redirect(url_for("tags.index"))
    if tag.find_tag(new_name):
        flash("El nombre de la etiqueta ya existe", "error")
        return redirect(url_for("tags.index"))
    updated_tag = tag.update_tag(existing_tag, new_name)
    if updated_tag is None:
        flash("El slug generado se repite", "error")
        return redirect(url_for("tags.index"))
    flash("Etiqueta actualizada con éxito", "success")
    return redirect(url_for("tags.index"))

@tags_bp.post("/create")
@check("tag_create")
def create_tag():
    name = request.form.get("name")
    if tag.find_tag(name):
        flash("La etiqueta ya existe", "error")
        return redirect(url_for("tags.index"))
    created_tag = tag.create_tag(name)
    if created_tag is None:
        flash("El slug generado se repite", "error")
        return redirect(url_for("tags.index"))
    flash("Etiqueta creada con éxito", "success")
    return redirect(url_for("tags.index"))


@tags_bp.post("/delete")
@check("tag_delete")
def delete_tag():
    tag_id = request.form.get("id")
    existing_tag = tag.find_tag_by_id(tag_id)
    if not existing_tag:
        flash("Etiqueta no encontrada", "error")
        return redirect(url_for("tags.index"))
    if tag.is_used(existing_tag):
        flash("No se puede eliminar la etiqueta porque está en uso", "error")
        return redirect(url_for("tags.index"))
    tag.delete_tag(existing_tag)
    flash("Etiqueta eliminada con éxito", "success")
    return redirect(url_for("tags.index"))

