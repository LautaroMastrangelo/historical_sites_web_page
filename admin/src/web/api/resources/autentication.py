from flask_restful import Resource
from flask import request, jsonify, current_app, make_response
from flask_jwt_extended import create_access_token, set_access_cookies
from src.core.services.google_auth_service import GoogleAuthService


class Auth(Resource):

    def post(self):
        try:
            data = request.get_json()
            token = data.get("credential")

            google_service = GoogleAuthService(current_app.config["GOOGLE_CLIENT_ID"])

            info = google_service.verify_token(token)
            user = google_service.get_or_create_user(info)

            access_token = create_access_token(identity=str(user.id))

            response = make_response(
                jsonify(
                    {
                        "message": "Inicio de sesión con Google exitoso.",
                        "access_token": access_token,
                        "user": {
                            "id": user.id,
                            "name": user.name,
                            "email": user.email,
                            "picture": user.picture,
                        },
                    }
                ),
                200,
            )

            set_access_cookies(response, access_token)
            return response

        except ValueError as e:
            return make_response(jsonify({"message": str(e)}), 401)

        except Exception as e:
            return make_response(jsonify({"message": f"Error interno: {str(e)}"}), 500)