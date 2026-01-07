from flask import Flask
from flask_restful import Api
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from src.web.handlers.auth import (
    check_permission,
    is_authenticated,
    is_super_admin,
    is_admin,
)
from src.web.handlers.jwt_handlers import configure_jwt_messages
from src.web.config import config
from src.web.middleware.flags_middleware import check_flags
from src.web.controllers import (
    error_controller,
    home_controller,
    issues,
    sitio_controller,
    propuesta_controller,
    usuario_controller,
    review_controller,
)
from src.web.controllers.super_admin_controller import super_admin_bp
from src.web.controllers.historical_sites import historical_sites_bp
from src.core import database, seeds
from src.web.controllers.auth import bp as auth_bp
from src.web.controllers.users import users_bp
from src.web.controllers.tags import tags_bp
from src.web.storage import storage
from src.core.audit.listeners import register_audit_listeners
import os
from src.web.api.routes import register_api_routes
from dotenv import load_dotenv


def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder, template_folder="templates")
    load_dotenv()
    app.config.from_object(config[env])
    database.init_app(app)

    storage.init_app(app)

    app.config["JWT_SECRET_KEY"] = app.config["SECRET_KEY"]
    CORS(
        app,
        resources={r"/api/*": {"origins": [
            "http://localhost:5173",
            "https://grupo38.proyecto2025.linti.unlp.edu.ar"
        ]}},
        supports_credentials=True,
    )


    jwt = JWTManager(app)
    configure_jwt_messages(app, jwt)

    api = Api(app)
    register_api_routes(api)

    register_audit_listeners()
    app.before_request(check_flags)

    app.register_blueprint(error_controller.error_bp)
    app.register_blueprint(home_controller.home_bp)
    app.register_blueprint(issues.issues_bp)
    app.register_blueprint(historical_sites_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(tags_bp)
    app.register_blueprint(sitio_controller.sitios)
    app.register_blueprint(usuario_controller.usuarios)
    app.register_blueprint(review_controller.reviews)
    app.register_blueprint(propuesta_controller.validacion)
    app.register_blueprint(super_admin_bp)

    app.jinja_env.globals["is_authenticated"] = is_authenticated
    app.jinja_env.globals["check_permission"] = check_permission
    app.jinja_env.globals["is_super_admin"] = is_super_admin
    app.jinja_env.globals["is_admin"] = is_admin

    @app.cli.command("reset-db")
    def reset_db():
        database.reset_db()

    @app.cli.command("seed-db")
    def seed_db():
        seeds.run()

    return app
