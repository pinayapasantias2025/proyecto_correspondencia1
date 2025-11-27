from flask import Blueprint
from app.controllers.EnviadosController import EnviadosController

# Blueprint para las acciones de enviados
enviados_bp = Blueprint("enviados", __name__, url_prefix="/enviados")

# Listar documentos enviados
enviados_bp.route("/list", methods=["GET"])(EnviadosController.list_enviados)

# Imprimir documento
enviados_bp.route("/imprimir/<int:doc_id>")(EnviadosController.imprimir)
# Imprimir documento word llenado
enviados_bp.route("/generar_word/<int:doc_id>")(EnviadosController.generar_word)

# Derivar copia
enviados_bp.route("/derivar_copia/<int:doc_id>", methods=["GET", "POST"])(EnviadosController.derivar_copia)

# Cancelar documento
enviados_bp.route("/cancelar/<int:doc_id>")(EnviadosController.cancelar)


# Editar documento
enviados_bp.route("/editar/<int:doc_id>", methods=["GET", "POST"])(EnviadosController.editar)

# Imprimir documento PDF llenado
enviados_bp.route("/generar_pdf/<int:doc_id>")(EnviadosController.generar_pdf)
