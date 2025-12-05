# app/routes/main_router.py
from flask import Blueprint
from app.controllers.EstadisticaController import EstadisticaController

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def index():
    return EstadisticaController.ver_estadisticas()
