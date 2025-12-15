# app/routes/notificacion_router.py
from flask import Blueprint
from app.controllers.NotificacionController import listar_notificaciones
from app import socketio

noti_bp = Blueprint("notificaciones", __name__, url_prefix="/notificaciones")

@noti_bp.route("/")
def lista():
    return listar_notificaciones()

@noti_bp.route("/emitir_prueba")
def emitir_prueba():
    socketio.emit("alerta_documento", {"mensaje": "🔔 Notificación en tiempo real funcionando ✅"})
    return "✅ Alerta emitida correctamente"
