from dotenv import load_dotenv
from flask import Flask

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

    return app
