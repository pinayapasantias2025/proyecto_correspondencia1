# app/controllers/NotificacionController.py
from datetime import datetime
from app.extensions import db
from app.models.Notificacion import Notificacion
from app import socketio  # ✅ ahora importamos desde app/__init__.py
from flask import send_file, flash

def crear_notificacion(mensaje, id_documentacion, id_usuario):
    """Crea una notificación y la emite en tiempo real"""
    nueva = Notificacion(
        mensaje=mensaje,
        fecha=datetime.now(),
        id_documentacion=id_documentacion,
        id_usuario=id_usuario
    )

    db.session.add(nueva)
    db.session.commit()

    # ✅ Enviar evento en tiempo real
    socketio.emit(
        "alerta_documento",
        {"mensaje": mensaje, "usuario": id_usuario},
        namespace="/"
    )
    print(f"🔔 Notificación emitida: {mensaje}")
    flash(f"📄 Archivo disponible: {mensaje}")
