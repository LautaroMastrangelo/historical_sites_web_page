from flask_restful import Resource
from flask import jsonify, make_response
from src.core.services.tag_service import TagService

class TagResource(Resource):
    """Recurso para obtener la lista de todos los tags"""
    def get(self):
        try:
            tags = TagService.get_all_tags()
            tags_data = [{"id": str(t.id), "name": t.name} for t in tags]
            return make_response(jsonify({"tags": tags_data}), 200)
        except Exception as e:
            return make_response(jsonify({"errors": [str(e)]}), 500)