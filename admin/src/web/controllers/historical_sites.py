from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app, abort, jsonify
from src.core import board, tag
from src.web.handlers.auth import login_required, check
from src.core.services.historical_site_service import SiteSearchService
from src.core.images import (
    get_site_cover_url_for_sites,
    list_site_images,
    add_site_image,
    delete_site_image,
    set_site_cover,
    update_site_image,
    reorder_site_images,
    DuplicateTitleError,
    InvalidImageFormatError,
    attach_total_images_to_sites
) 

from src.core.services.historical_site_service import SiteGetDataService
from src.core.services.verification_service import SiteVerificationService


historical_sites_bp = Blueprint("historical_sites", __name__, url_prefix="/sitios")

@historical_sites_bp.get("/")
@login_required
@check("site_index")
def index():
    sites_data = SiteGetDataService.get_sites_data(request.args)
   
    site_ids = [s['id'] for s in sites_data["sites"]]
    cover_urls = get_site_cover_url_for_sites(site_ids)

    for site in sites_data["sites"]:
        site["cover_image_url"] = cover_urls.get(site["id"])

    return render_template(
        "historical_sites/index.html",
        **sites_data
    )

@historical_sites_bp.get("/add")
@login_required
@check("issue_new")
def add():
    from datetime import datetime
    tags_list = tag.list_tags()
    return render_template("historical_sites/add.html", tags=tags_list, current_year=datetime.now().year)


@historical_sites_bp.post("/create")
@login_required
@check("issue_create")
def create_site():
    form_data = {
        'name': request.form.get("name"),
        'brief_description': request.form.get("brief_description"),
        'full_description': request.form.get("full_description"),
        'city': request.form.get("city"),
        'province': request.form.get("province"),
        'year_of_inauguration': request.form.get("year_of_inauguration"),
        'category': request.form.get("category"),
        'state_of_conservation': request.form.get("state_of_conservation"),
        'visible': request.form.get("visible"),
        'lat': request.form.get("lat"),
        'lon': request.form.get("lon"),
        'tags': request.form.getlist("tags")
    }

    errors, validated_data = SiteVerificationService.validate_site_create_data(form_data)
    if errors:
        for error in errors:
            flash(error, "danger")
        from datetime import datetime
        return render_template("historical_sites/add.html", current_year=datetime.now().year, form=request.form)

    visible = request.form.get("visible") == "on"

    from datetime import datetime, timezone
    reg_date_val = datetime.now(timezone.utc).date()

    try:
        site = board.create_historical_site(
            name=validated_data['name'],
            brief_description=validated_data['brief_description'],
            full_description=validated_data['full_description'],
            city=validated_data['city'],
            province=validated_data['province'],
            year_of_inauguration=validated_data['year_of_inauguration'],
            category=validated_data['category'],
            state_of_conservation=validated_data['state_of_conservation'],
            visible=visible,
            lat=validated_data['lat'],
            lon=validated_data['lon'],
            registration_date=reg_date_val,
        )

        if validated_data['tags_ids']:
            all_tags = tag.list_tags()
            selected_tags = [t for t in all_tags if str(t.id) in validated_data['tags_ids']]
            board.assign_tags_to_site(site, selected_tags)

    except Exception as e:
        flash(f"Error al guardar el sitio: {str(e)}", "danger")
        from datetime import datetime
        return render_template("historical_sites/add.html", current_year=datetime.now().year, form=request.form)

    flash("Sitio histórico creado con éxito", "success")
    return redirect(url_for("historical_sites.index"))

@historical_sites_bp.post('/delete/<int:site_id>')
@login_required
@check('issue_delete')
def delete(site_id):
    try:
        board.delete_historical_site(site_id)
        flash('Sitio eliminado correctamente', 'success')
    except Exception as e:
        flash(f'Error al eliminar el sitio: {str(e)}', 'danger')

    return redirect(url_for('historical_sites.index'))

@historical_sites_bp.get('/edit/<int:site_id>')
@login_required
@check('issue_edit')
def edit(site_id):
    sites, _ = board.list_historical_sites()
    site = next((s for s in sites if s['id'] == site_id), None)
    if not site:
        flash('Sitio no encontrado', 'danger')
        return redirect(url_for('historical_sites.index'))

    tags_list = tag.list_tags()
    selected_tags = board.get_tags_by_site_id(site_id)
    selected_tag_ids = [t['id'] for t in selected_tags]

    from datetime import datetime
    return render_template(
        'historical_sites/edit.html',
        site=site,
        tags=tags_list,
        selected_tag_ids=selected_tag_ids,
        current_year=datetime.now().year
    )


@historical_sites_bp.post('/update/<int:site_id>')
@login_required
@check('issue_edit')
def update(site_id):
    form_data = {
        'name': request.form.get('name'),
        'brief_description': request.form.get('brief_description'),
        'full_description': request.form.get('full_description'),
        'city': request.form.get('city'),
        'province': request.form.get('province'),
        'year_of_inauguration': request.form.get('year_of_inauguration'),
        'category': request.form.get('category'),
        'state_of_conservation': request.form.get('state_of_conservation'),
        'visible': request.form.get('visible'),
        'lat': request.form.get('lat'),
        'lon': request.form.get('lon'),
        'tags': request.form.getlist("tags")
    }

    errors, validated_data = SiteVerificationService.validate_site_create_data(form_data)
    if errors:
        for error in errors:
            flash(error, "danger")

        from datetime import datetime
        sites, _ = board.list_historical_sites()
        site = next((s for s in sites if s['id'] == site_id), None)
        tags_list = tag.list_tags()
        selected_tags = board.get_tags_by_site_id(site_id)
        selected_tag_ids = [t['id'] for t in selected_tags]

        return render_template(
            'historical_sites/edit.html',
            site=site,
            tags=tags_list,
            selected_tag_ids=selected_tag_ids,
            current_year=datetime.now().year,
            form=request.form
        )

    visible = request.form.get('visible') == 'on'

    try:
        site_assigned = board.update_historical_site(
            site_id,
            name=validated_data['name'],
            brief_description=validated_data['brief_description'],
            full_description=validated_data['full_description'],
            city=validated_data['city'],
            province=validated_data['province'],
            year_of_inauguration=validated_data['year_of_inauguration'],
            category=validated_data['category'],
            state_of_conservation=validated_data['state_of_conservation'],
            visible=visible,
            lat=validated_data['lat'],
            lon=validated_data['lon'],
        )

        all_tags = tag.list_tags()
        selected_tags = [t for t in all_tags if str(t.id) in validated_data['tags_ids']] if validated_data['tags_ids'] else []
        board.assign_tags_to_site(site_assigned, selected_tags)

    except Exception as e:
        flash(f'Error al actualizar el sitio: {str(e)}', 'danger')

        from datetime import datetime
        sites, _ = board.list_historical_sites()
        site = next((s for s in sites if s['id'] == site_id), None)

        return render_template(
            'historical_sites/edit.html',
            site=site,
            current_year=datetime.now().year,
            form=request.form
        )

    flash('Sitio actualizado correctamente', 'success')
    return redirect(url_for('historical_sites.index'))

@historical_sites_bp.get("/historial")
@login_required
def historial_sitios():
    from src.core.board.historial_sitios import HistoricalSiteAudit
    from src.core.database import db
    from sqlalchemy.orm import joinedload

    historial_sitios = db.session.query(HistoricalSiteAudit).options(
        joinedload(HistoricalSiteAudit.user),
        joinedload(HistoricalSiteAudit.historical_site)
    ).order_by(HistoricalSiteAudit.timestamp.desc()).all()

    return render_template("historical_sites/historial.html", historial_sitios=historial_sitios)

@historical_sites_bp.route("/<int:site_id>/imagenes")
@login_required
@check("site_index")
def images(site_id):
    sites, _ = board.list_historical_sites()
    site = next((s for s in sites if s['id'] == site_id), None)
    if not site:
        flash("Sitio no encontrado.", "danger")
        return redirect(url_for("historical_sites.index"))

    images = list_site_images(site_id) or []
    
    portada = next((img for img in images if getattr(img, "is_cover", False)), None)
    if portada is None and images:
        portada = images[0]

    return render_template(
        "images/ver_imagenes.html",
        site=site,
        images=images,
        MAX_IMAGES=10
    )


@historical_sites_bp.route("/<int:site_id>/subir", methods=["POST"])
@login_required
@check("site_edit")
def upload_image(site_id):
    file = request.files.get("file")
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "")
    is_cover = request.form.get("is_cover") == "on"

    if not file or not file.filename:
        flash("No se seleccionó ningún archivo.", "warning")
        return redirect(url_for(".images", site_id=site_id))

    if not title:
        flash("El título es un campo obligatorio.", "warning")
        return redirect(url_for(".images", site_id=site_id))

    MAX_FILE_SIZE = 5 * 1024 * 1024
    file.seek(0, 2)
    if file.tell() > MAX_FILE_SIZE:
        flash("El archivo supera el tamaño máximo de 5 MB.", "danger")
        return redirect(url_for(".images", site_id=site_id))
    file.seek(0)

    try:
        file_bytes = file.read()
        add_site_image(
            site_id=site_id,
            data=file_bytes,
            filename=file.filename,
            content_type=file.content_type,
            title=title,
            description=description,
            is_cover=is_cover
        )
        flash("Imagen subida correctamente.", "success")
    except DuplicateTitleError as e:
        current_app.logger.info("Título duplicado al subir imagen sitio %s: %s", site_id, title)
        flash(f"Error al subir imagen: {e}", "danger")
    except InvalidImageFormatError as e:
        current_app.logger.info("Formato inválido al subir imagen sitio %s: %s", site_id, str(e))
        flash(f"Error al subir imagen: {e}", "danger")
    except ValueError as e:
       
        current_app.logger.warning("Error conocido al subir imagen: %s", e)
        flash(f"Error al subir imagen: {e}", "danger")
    except Exception as e:
        current_app.logger.error(f"Error inesperado al subir imagen: {e}", exc_info=True)
        flash("Error al subir imagen: Ocurrió un error inesperado.", "danger")

    return redirect(url_for(".images", site_id=site_id))


@historical_sites_bp.route("/<int:site_id>/<int:image_id>/eliminar", methods=["POST"])
@login_required
@check("site_delete")
def remove_image(site_id, image_id):
    try:
        delete_site_image(site_id, image_id)
        flash("Imagen eliminada correctamente.", "success")
    except Exception as e:
        current_app.logger.error(f"Error al eliminar imagen: {e}")
        flash("Ocurrió un error inesperado al eliminar la imagen.", "danger")

    return redirect(url_for(".images", site_id=site_id))


@historical_sites_bp.route("/<int:site_id>}/<int:image_id>/portada", methods=["POST"])
@login_required
@check("site_edit")
def set_cover_image(site_id, image_id):
    try:
        set_site_cover(site_id, image_id)
        flash("La imagen de portada fue actualizada.", "success")
    except Exception as e:
        current_app.logger.error(f"Error al establecer portada: {e}")
        flash("Ocurrió un error inesperado.", "danger")

    return redirect(url_for(".images", site_id=site_id))


@historical_sites_bp.route("/<int:site_id>/reordenar", methods=["POST"])
@login_required
@check("site_edit")
def reorder_images(site_id):
    data = request.get_json()
    ordered_ids = data.get("ordered_ids")

    if not ordered_ids:
        return jsonify({"success": False, "message": "No se proporcionó un orden."}), 400

    try:
        reorder_site_images(site_id, ordered_ids)
        return jsonify({"success": True})
    except Exception as e:
        current_app.logger.error(f"Error al reordenar imágenes: {e}")
        return jsonify({"success": False, "message": "Error interno."}), 500


@historical_sites_bp.route("/api/sites")
def api_list_sites():
    sites, total = board.list_historical_sites(page=1, per_page=1000)
    sites = attach_total_images_to_sites(sites)
    return jsonify({"sites": sites, "total": total})