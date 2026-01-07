from flask_restful import Resource
from flask import jsonify, make_response
from src.core import board

class HistoricalSiteVisitResource(Resource):
    def post(self, site_id):
        site = board.get_site_by_id(site_id)

        if not site:
            return make_response(jsonify({"error": "Sitio no encontrado"}), 404)    
        
        site.increment_visits()
        return make_response(jsonify({
            "message": "Visita registrada",
            "visits": site.visits
        }), 200)