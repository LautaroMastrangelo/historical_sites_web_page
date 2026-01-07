from flask_restful import Resource
from flask import request, jsonify, make_response
from src.core.services.historical_site_service import SiteGetDataService
from src.core.services.verification_service import SiteVerificationService
from flask_jwt_extended import jwt_required
from src.core import board, tag
from src.core.images import get_site_cover_url_for_sites, get_site_image_urls_for_sites

class SiteResource(Resource):
    def get(self, site_id):
        site = board.get_site_by_id(site_id)
        if not SiteVerificationService.site_id_exists(site_id):
            return make_response(jsonify({"error": "Sitio no encontrado"}), 404)
        
        return make_response(jsonify({"site": site.to_dict()}), 200)

class HistoricalSitesResource(Resource):
    def get(self):
        sites_data = SiteGetDataService.get_sites_data(request.args)
        return make_response(jsonify({"sites": sites_data['sites']}), 200)

    @jwt_required()
    def post(self):
        json_data = request.get_json()
        form_data = {
            'name': json_data.get("name"),
            'brief_description': json_data.get("brief_description"),
            'full_description': json_data.get("full_description"),
            'city': json_data.get("city"),
            'province': json_data.get("province"),
            'year_of_inauguration': json_data.get("year_of_inauguration"),
            'category': json_data.get("category"),
            'state_of_conservation': json_data.get("state_of_conservation"),
            'visible': json_data.get("visible"),
            'lat': json_data.get("lat"),
            'lon': json_data.get("lon"),
            'tags': json_data.get("tags", []),
            'inserted_at': json_data.get("inserted_at"),
        }

        errors, validated_data = SiteVerificationService.validate_site_create_data(form_data)

        if errors:
            return make_response(jsonify({"errors": errors}), 400)
        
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
                lat=validated_data['lat'],
                lon=validated_data['lon'],
                registration_date=reg_date_val,
            )

            if validated_data['tags']:
                all_tags = tag.list_tags()
                selected_tags = [t for t in all_tags if str(t.name) in validated_data['tags']]
                board.assign_tags_to_site(site, selected_tags)

        except Exception as e:
            return make_response(jsonify({"errors": [str(e)]}), 500)
        
        response = site.to_dict()
        return make_response(jsonify(response), 201)