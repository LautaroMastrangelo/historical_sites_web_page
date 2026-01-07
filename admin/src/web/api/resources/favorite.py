from src.core.services.verification_service import FavoriteVerificationService
from flask_restful import Resource
from flask import jsonify, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.core.services.favorite import FavoriteService
from src.core.database import db


class FavoriteResource(Resource):

    @jwt_required(optional=True)
    def get(self):
        user_id = get_jwt_identity()
        if not user_id:
            return jsonify([], 401)
        favorites = FavoriteService.get_user_favorites(user_id)
        favorite_list = [site.to_dict() for site in favorites]
        return make_response(jsonify({"favorites": favorite_list}), 200)

    @jwt_required()
    def put(self, site_id):
        user_id = get_jwt_identity()
        errors = FavoriteVerificationService.verify_favorite(
            {"user_id": user_id, "site_id": site_id}
        )
        if errors:
            return make_response(jsonify({"error": errors}), 400)
        result = FavoriteService.add_favorite_site(user_id, site_id)
        return make_response(jsonify(result), 200)

    @jwt_required()
    def delete(self, site_id):
        try:
            user_id = get_jwt_identity()
            if not user_id:
                return make_response(jsonify({"error": "No autorizado"}), 401)

            result = FavoriteService.remove_favorite_site(user_id, site_id)

            return make_response("", 204)

        except ValueError as e:
            return make_response(jsonify({"error": str(e)}), 404)
        except Exception as e:
            db.session.rollback()
            return make_response(jsonify({"error": "Error interno del servidor"}), 500)
