from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.core.services.verification_service import SiteVerificationService, ReviewVerificationService 
from src.core.services.review_service import ReviewGetService
from src.core import board

class SiteReviewsResource(Resource):
    def get(self, site_id):
        if not SiteVerificationService.site_id_exists(site_id):
            return make_response(jsonify({"error": "Sitio no encontrado"}), 404)
        reviews_data, total = ReviewGetService.get_approved_reviews_for_site(site_id)
        return make_response(jsonify({
            "reviews": reviews_data,
            "total": total
        }), 200)
    
    @jwt_required()
    def post(self, site_id):
        if not SiteVerificationService.site_id_exists(site_id):
            return make_response(jsonify({"error": "Sitio no encontrado"}), 404)
        review_data = request.get_json()
        review_data["user_id"] = get_jwt_identity()
        review_data["site_id"] = site_id
        
        existing_review = ReviewGetService.get_user_reviews_on_site(review_data["user_id"], site_id)
        if existing_review:
            return make_response(jsonify({"error": "Ya has enviado una reseña para este sitio"}), 400)

        errors = ReviewVerificationService.validate_review_data(review_data)
        if errors:
            return make_response(jsonify({"errors": errors}), 400)

        board.create_review(**review_data)
        
        return make_response(jsonify({"message": "Reseña recibida, porfavor espere mientras es revisada"}), 201)

class ReviewsResource(Resource):
    def get(self, site_id, review_id):
        if not SiteVerificationService.site_id_exists(site_id):
            return make_response(jsonify({"error": "Sitio no encontrado"}), 404)
        review = ReviewGetService.get_review_by_id(review_id)
        if not review:
            return make_response(jsonify({"error": "Reseña no encontrada"}), 404)
        return make_response(jsonify({"review": review}), 200)
    
    @jwt_required()
    def delete(self, review_id, site_id):
        if not SiteVerificationService.site_id_exists(site_id):
            return make_response(jsonify({"error": "Sitio no encontrado"}), 404)
        review = ReviewGetService.get_review_by_id(review_id)
        if not review:
            return make_response(jsonify({"error": "Reseña no encontrada"}), 404)
        user_id = get_jwt_identity()
        if int(review.get("user_id")) != int(user_id):
            return make_response(jsonify({"error": "No autorizado para eliminar esta reseña"}), 403)
        board.eliminate_review(review_id)
        return make_response(jsonify({"message": "Reseña eliminada exitosamente"}), 200)
    
class UserReviewsResource(Resource):

    def get(self, user_id):
        """Devuelve todas las reviews del usuario indicado."""
        reviews_data, total = ReviewGetService.get_user_reviews(user_id)
        response = make_response(jsonify({
            "reviews": reviews_data,
            "total": total
        }), 200)

        return response
