from flask import Blueprint
from app.controllers.ArchivadosController import ArchivadosController

# Blueprint para manejar los archivos clasificados
archivados_bp = Blueprint("archivados", __name__, url_prefix="/archivados")

# Listar clasificaciones (archivos)
archivados_bp.route("/listar")(ArchivadosController.list_archivos)

# Abrir documentos archivados por clasificación
archivados_bp.route("/abrir/<int:id_clasificacion>")(ArchivadosController.abrir_archivo)

# Desarchivar un documento
archivados_bp.route("/desarchivar/<int:id>", methods=["POST"])(ArchivadosController.desarchivar_documento)

# Crear nuevo archivo
# Nuevo: mostrar formulario
archivados_bp.route("/crear")(ArchivadosController.crear_archivo)

# Nuevo: procesar formulario
archivados_bp.route("/crear", methods=["POST"])(ArchivadosController.guardar_archivo)
