# app/__init__.py
from flask import Flask
from config import Config
from .extensions import db, migrate, bcrypt

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)

    # Importar modelos para registrar
    from app import models

    # Registrar blueprints
    from app.routes.main_router import main_bp
    app.register_blueprint(main_bp)

    from app.routes.auth_router import auth_bp
    app.register_blueprint(auth_bp)

    from app.routes.doc_router import doc_bp
    app.register_blueprint(doc_bp)

    from app.routes.div_router import div_bp
    app.register_blueprint(div_bp)
    return app
