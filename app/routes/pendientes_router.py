from flask import Blueprint
from app.controllers.PendientesController import PendientesController

# Blueprint para manejar documentos entrantes
pendientes_bp = Blueprint("pendientes", __name__, url_prefix="/pendientes")

# Listar documentos entrantes
pendientes_bp.route("/listar")(PendientesController.list_pendientes)

# Marcar documento como recibido
pendientes_bp.route("/archivar/<int:id>", methods=["GET", "POST"])(PendientesController.archivar_documento)

