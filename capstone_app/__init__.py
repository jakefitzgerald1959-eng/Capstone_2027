from dotenv import load_dotenv
from flask import Flask, jsonify

load_dotenv()

from .config import config_map
from .extensions import db, migrate


def create_app(config_name="development"):
    app = Flask(__name__)
    config_class = config_map.get(config_name, config_map["development"])
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    from . import models  # noqa: F401
    from .auth.routes import auth_bp
    from .main import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    from capstone_app.profile.routes import profile_bp
    app.register_blueprint(profile_bp)
    from capstone_app.admin.routes import admin_bp
    from capstone_app.orders.routes import orders_bp
    app.register_blueprint(admin_bp)
    app.register_blueprint(orders_bp)
    from capstone_app.cli import register_cli
    register_cli(app)

    @app.errorhandler(400)
    def bad_request_error(err):
        description = getattr(err, "description", None)
        message = description if isinstance(description, str) and description else "Invalid request."
        return jsonify({"error": "validation_error", "message": message}), 400

    @app.errorhandler(401)
    def unauthorized_error(err):
        return jsonify({"error": "unauthorized", "message": "Missing or invalid token."}), 401

    @app.errorhandler(403)
    def forbidden_error(err):
        return jsonify({"error": "forbidden", "message": "You do not have access to this resource."}), 403

    @app.errorhandler(404)
    def not_found_error(err):
        return jsonify({"error": "not_found", "message": "Resource not found."}), 404

    @app.errorhandler(405)
    def method_not_allowed_error(err):
        return jsonify({"error": "method_not_allowed", "message": "Method not allowed on this endpoint."}), 405

    @app.errorhandler(500)
    def internal_server_error(err):
        return jsonify({"error": "server_error", "message": "An unexpected error occurred."}), 500

    return app
