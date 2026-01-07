from flask import Blueprint, render_template, flash, redirect, url_for, Response, make_response, request, session, abort, current_app
from flask import Blueprint, render_template, flash, redirect, url_for, Response,  make_response, request, session
from src.core.services.historical_site_service import SiteSearchService
from src.core import board, images
from src.core.images import get_site_cover_url
from src.web.handlers.auth import login_required, check_permission, check
import csv
import io 
from datetime import datetime
from zoneinfo import ZoneInfo
import traceback

sitios = Blueprint("sitios", __name__)

@sitios.route("/Gestion_sitios")
@login_required
def Gestion_sitios():
    from src.core import board
    if not check_permission('issue_index'):
        flash('No tenés permisos para acceder a la gestión. Si creés que deberías, contactá al administrador.', 'warning')
        return redirect(url_for('home.home'))

    from flask import request
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 25, type=int)
    per_page = min(per_page, 25)
    items, total = board.list_historical_sites(page=page, per_page=per_page)
    total_pages = (total + per_page - 1) // per_page if per_page else 1

    try:
        site_ids = [s.get("id") for s in items]
        covers = images.get_site_cover_url_for_sites(site_ids)
        for site in items:
            site["cover_image_url"] = covers.get(site.get("id"))
    except Exception:
        current_app.logger.exception("Error asignando portada a listados de sitios")
        for site in items:
            site["cover_image_url"] = None

    return render_template("Gestion_sitios.html", sites=items, page=page, per_page=per_page, total=total, total_pages=total_pages)

@sitios.route("/Gestion_sitios/export_csv")
@login_required
@check('sitio_export')
def export_csv():
    ''' Funcion para exportar los sitios historicos a un archivo CSV
    zone info es para que tome la zona horaria de Argentina
    el traceback sirve porque muestra el error y en que linea se produjo el mismo'''
    try:
        search = request.args.get('search', '')
        city = request.args.get('city', '')
        province = request.args.get('province', '')
        state = request.args.get('state_of_conservation', '')
        tags_ids = request.args.getlist('tags')
        date_from = request.args.get('date_from', '')
        date_to = request.args.get('date_to', '')
        visible_values = request.args.getlist('visible')
        visible = None
        if visible_values:
            if '1' in visible_values:
                visible = '1'
            elif '0' in visible_values:
                visible = '0'
        order_by = request.args.get('order_by', 'inserted_at')
        order_dir = request.args.get('order_dir', 'desc')

        service = SiteSearchService()
        sitios, total = service.search(
            search=search,
            city=city,
            province=province,
            state_of_conservation=state,
            tags_ids=tags_ids,
            date_from=date_from,
            date_to=date_to,
            visible=visible,
            order_by=order_by,
            order_dir=order_dir,
            page=1,
            per_page=99999)

        for site in sitios:
            site_tags = board.get_tags_by_site_id(site.get("id"))
            site["tags"] = [t["name"] if isinstance(t, dict) else t.name for t in site_tags]

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "ID del sitio",
            "Nombre",
            "Descripción breve",
            "Ciudad",
            "Provincia",
            "Estado de conservación",
            "Fecha de registro",
            "Coordenadas de geolocalización",
            "Tags asociados"
        ])

        for site in sitios:
            tags = ";".join(site.get("tags", [])) if isinstance(site.get("tags"), list) else site.get("tags", "")
            coords = f"{site.get('lat', '')} {site.get('lon', '')}"
            writer.writerow([
                site.get("id"),
                site.get("name", ""),
                site.get("brief_description", ""),
                site.get("city", ""),
                site.get("province", ""),
                site.get("state_of_conservation", ""),
                site.get("inserted_at", ""),
                coords,
                tags ])

        output.seek(0)
        
        timestamp = datetime.now(ZoneInfo("America/Argentina/Buenos_Aires")).strftime("%Y%m%d_%H%M")
        filename = f"sitios_{timestamp}.csv"

        response = make_response(output.getvalue())
        response.headers["Content-Disposition"] = f"attachment; filename={filename}"
        response.headers["Content-type"] = "text/csv; charset=utf-8"
        return response

    except Exception as e:
        
        print("ERROR EXPORT CSV:", traceback.format_exc())
        return f"Error generando CSV: {e}", 500