from google.oauth2 import id_token
from google.auth.transport import requests as grequests
from src.core import auth


class GoogleAuthService:

    def __init__(self, google_client_id):
        self.google_client_id = google_client_id

    def verify_token(self, token):
        """Verifica el token con Google y devuelve info decodificada"""
        try:
            return id_token.verify_oauth2_token(
                token, grequests.Request(), self.google_client_id
            )
        except Exception as e:
            raise ValueError(f"Token inválido: {str(e)}")

    def get_or_create_user(self, info):
        """Busca o crea un usuario usando la info de Google"""

        email = info.get("email")
        if not email:
            raise ValueError("No se pudo obtener el email")

        user = auth.find_user(email)

        if not user:
            user = auth.create_user(
                google=True,
                id_google=info.get("sub"),
                email=email,
                name=info.get("given_name") or "",
                last_name=info.get("family_name") or "",
                picture=info.get("picture") or None,
            )

        return user