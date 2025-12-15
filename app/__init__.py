# app/__init__.py
from flask import Flask
from flask_apscheduler import APScheduler
from flask_socketio import SocketIO
from config import Config
from .extensions import db, migrate, bcrypt
from datetime import datetime


# =====================
# 🔹 Instancias globales
# =====================
db.init_app
scheduler = APScheduler()
socketio = SocketIO(cors_allowed_origins="*")  # ✅ permite conexiones del navegador


# =====================
# 🔹 Verificar plazos (job programado)
# =====================
def verificar_plazos(app):
    """Verifica documentos próximos a vencer y crea notificación en BD + tiempo real."""
    from app.models.Documentacion import Documentacion
    # 👇 Importar aquí, dentro de la función (evita el import circular)
    from app.controllers.NotificacionController import crear_notificacion

    with app.app_context():
        documentos = Documentacion.query.filter_by(estado='Recibido').all()

        for doc in documentos:
            if doc.fecha_limite:
                horas_restantes = (doc.fecha_limite - datetime.now()).total_seconds() / 3600
                if 0 < horas_restantes <= 24:
                    mensaje = f"⚠️ El documento {doc.num_hr} vence en menos de 24 horas p*ta."
                    crear_notificacion(mensaje, doc.id, doc.id_usuario)
                    print(f"[ALERTA EMITIDA] {mensaje}")


# =====================
# 🔹 create_app()
# =====================
def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Inicializar extensiones
    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    socketio.init_app(app)  # ✅ Aquí se vincula correctamente a la app Flask

    # Inicializar y ejecutar scheduler
    scheduler.init_app(app)
    scheduler.start()

    # Agregar tarea recurrente (cada 10 segundos en pruebas)
    scheduler.add_job(
        id="verificar_plazos",
        func=lambda: verificar_plazos(app),
        trigger="interval",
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
    from app.routes.notificacion_router import noti_bp
    from app.routes.estadistica_router import estadistica_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(doc_bp)
    app.register_blueprint(div_bp)
    app.register_blueprint(entrantes_bp)
    app.register_blueprint(pendientes_bp)
    app.register_blueprint(enviados_bp)
    app.register_blueprint(archivados_bp)
    app.register_blueprint(noti_bp)
    app.register_blueprint(estadistica_bp)

    return app, socketio  # ✅ Devolvemos ambos correctamente
