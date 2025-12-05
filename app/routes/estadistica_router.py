# app/routes/estadistica_router.py
from flask import Blueprint
from app.controllers.EstadisticaController import EstadisticaController

estadistica_bp = Blueprint("estadistica", __name__, url_prefix="/estadistica")

# Ruta para ver estadísticas
estadistica_bp.add_url_rule(
    "/ver",
    view_func=EstadisticaController.ver_estadisticas
)
