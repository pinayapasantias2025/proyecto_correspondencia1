# app/__init__.py
from flask import Flask
from flask_apscheduler import APScheduler
from config import Config
from .extensions import db, migrate, bcrypt
from datetime import datetime
from app.models.Documentacion import Documentacion  # ✅ Import necesario

scheduler = APScheduler()

def verificar_plazos():
    """Tarea automática que revisa documentos con plazo próximo a vencer"""
    with scheduler.app.app_context():
        documentos = Documentacion.query.filter_by(estado='Recibido').all()
        for doc in documentos:
            if doc.fecha_limite:
                horas_restantes = (doc.fecha_limite - datetime.now()).total_seconds() / 3600
                if 0 < horas_restantes <= 24:
                    # Aquí podrías enviar email, registrar alerta, etc.
                    print(f"⚠️ ALERTA: El documento HR#{doc.id} vence en menos de 24 horas.")


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Inicializar extensiones
    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)

    # Inicializar scheduler
    scheduler.init_app(app)
    scheduler.start()

    # 🔹 Programar tarea recurrente (cada hora)
    scheduler.add_job(
        id='verificar_plazos',
        func=verificar_plazos,
        trigger='interval',
        seconds=10
        #hours=1
    )

    # Importar modelos
    from app import models

    # Registrar blueprints
    from app.routes.main_router import main_bp
    from app.routes.auth_router import auth_bp
    from app.routes.doc_router import doc_bp
    from app.routes.div_router import div_bp
    from app.routes.entrantes_router import entrantes_bp
    from app.routes.pendientes_router import pendientes_bp
    from app.routes.enviados_router import enviados_bp
    from app.routes.archivados_router import archivados_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(doc_bp)
    app.register_blueprint(div_bp)
    app.register_blueprint(entrantes_bp)
    app.register_blueprint(pendientes_bp)
    app.register_blueprint(enviados_bp)
    app.register_blueprint(archivados_bp)

    return app
