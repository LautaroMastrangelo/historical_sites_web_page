from flask import jsonify, make_response
from flask_jwt_extended.exceptions import NoAuthorizationError

"""TODO revisar estos handlers cuando implemente las cookies"""
def configure_jwt_messages(app, jwt_manager):
    """Configura los mensajes de error para JWT"""

    @jwt_manager.unauthorized_loader
    def unauthorized_callback(reason):
        return make_response(jsonify({"message": "Token de acceso requerido"}), 401)

    @jwt_manager.invalid_token_loader
    def invalid_token_callback(reason):
        return make_response(jsonify({"message": "Token inválido"}), 401)

    @jwt_manager.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return make_response(jsonify({"message": "Token expirado"}), 401)

    @jwt_manager.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return make_response(jsonify({"message": "Token revocado"}), 401)

    @app.errorhandler(NoAuthorizationError)
    def handle_no_auth_error(e):
        return make_response(jsonify({"message": "Token de acceso requerido"}), 401)