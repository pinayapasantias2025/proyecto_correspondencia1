from flask import render_template, redirect, url_for, flash
from app.models.Documentacion import Documentacion
from app.models.Clasificacion import Clasificacion
from app.models.DocumentacionClasificacion import DocumentacionClasificacion
from app import db
from datetime import datetime

from app.utils.decorators import login_required


class ArchivadosController:

    @staticmethod
    @login_required
    def list_archivos():
        """Muestra todas las clasificaciones (carpetas) disponibles"""
        clasificaciones = Clasificacion.query.all()
        return render_template("documents/archivados.html", clasificaciones=clasificaciones)

    @staticmethod
    @login_required
    def abrir_archivo(id_clasificacion):
        """Muestra los documentos archivados dentro de una clasificación"""
        clasificacion = Clasificacion.query.get_or_404(id_clasificacion)

        # Obtenemos los documentos asociados a esa clasificación con estado archivado
        documentos_archivados = (
            db.session.query(Documentacion)
            .join(DocumentacionClasificacion)
            .filter(
                DocumentacionClasificacion.id_clasificacion == id_clasificacion,
                Documentacion.estado == "archivado"
            )
            .all()
        )

        return render_template(
            "documents/list_archivados.html",
            clasificacion=clasificacion,
            documentos=documentos_archivados
        )

    @staticmethod
    @login_required
    def desarchivar_documento(id):
        """Permite desarchivar un documento"""
        doc = Documentacion.query.get_or_404(id)
        doc.estado = "Recibido"
        doc.fecha_archivado = None

        # Eliminamos relación en documentacion_clasificacion
        rel = DocumentacionClasificacion.query.filter_by(id_documentacion=id).first()
        if rel:
            db.session.delete(rel)

        db.session.commit()
        flash(f"El documento HR#{doc.num_hr} fue desarchivado exitosamente.", "success")
        return redirect(url_for("archivados.list_archivos"))

    @staticmethod
    @login_required
    def crear_archivo():
        """Simula creación de un nuevo archivo."""
        # En producción, redirigiría a un formulario real
        flash("Funcionalidad para crear nuevo archivo aún en desarrollo.", "info")
        return redirect(url_for("archivados.list_archivos"))
