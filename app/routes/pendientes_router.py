from flask import Blueprint
from app.controllers.PendientesController import PendientesController

pendientes_bp = Blueprint("pendientes", __name__, url_prefix="/pendientes")

pendientes_bp.route("/listar")(PendientesController.list_pendientes)
pendientes_bp.route("/archivar/<int:id>", methods=["GET", "POST"])(PendientesController.archivar_documento)
pendientes_bp.route("/derivar/<int:doc_id>", methods=["GET", "POST"])(PendientesController.derivar_documento)
pendientes_bp.route("/historial/<int:doc_id>")(PendientesController.historial_documento)
