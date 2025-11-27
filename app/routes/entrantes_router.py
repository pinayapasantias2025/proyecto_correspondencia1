from flask import Blueprint
from app.controllers.EntrantesController import EntrantesController

# Blueprint para manejar documentos entrantes
entrantes_bp = Blueprint("entrantes", __name__, url_prefix="/entrantes")

# Listar documentos entrantes
entrantes_bp.route("/listar")(EntrantesController.list_entrantes)

# Marcar documento como recibido
entrantes_bp.route("/recibir/<int:id>", methods=["POST"])(EntrantesController.recibir_documento)

# Marcar documento como recibido a list
entrantes_bp.route("/recibir2/<int:id>", methods=["POST"])(EntrantesController.recibir_doc)
