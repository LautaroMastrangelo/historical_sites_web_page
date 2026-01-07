from flask import jsonify
from flask_restful import Resource

class GetRoutes(Resource):
    def get(self):
        routes = {
            "sites": {
                "list": "/api/sites",
                "create": "/api/sites",
                "detail": "/api/sites/{id}",
                "visit": "/api/sites/{id}/visit",
            },
            "auth": {
                "authenticate": "/api/auth"
            },
            "config": {
                "routes": "/api/routes.json"
            },
            "reviews": {
                "list_for_site": "/api/sites/{site_id}/reviews",
                "list_for_user": "/api/users/{user_id}/reviews",
                "create": "/api/sites/{site_id}/reviews",
                "detail": "/api/sites/{site_id}/reviews/{review_id}",
                "eliminate": "/api/sites/{site_id}/reviews/{review_id}",
            },
            "tags": {
                "list": "/api/sites/tags",
                "detail": "/api/sites/tags/{id}",
            },
            "favorites": {
                "list": "/api/me/favorites",
                "add": "/api/sites/{site_id}/favorite",
                "remove": "/api/sites/{site_id}/favorite"
            },
        }
        return jsonify(routes)
