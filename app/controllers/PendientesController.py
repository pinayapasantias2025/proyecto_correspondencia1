from flask import render_template, redirect, url_for, flash, request
from datetime import datetime
from app.models.Documentacion import Documentacion
from app.models.Clasificacion import Clasificacion
from app.models.DocumentacionClasificacion import DocumentacionClasificacion
#from flask_login import current_user
from app import db

class PendientesController:
    @staticmethod
    def list_pendientes():
        documentos = Documentacion.query.filter_by(estado='Recibido').all()
        return render_template('documents/list_pendientes.html', documentos=documentos)

    @staticmethod
    def archivar_documento(id):
        doc = Documentacion.query.get_or_404(id)
        clasificaciones = Clasificacion.query.all()

        # Si el usuario envió el formulario
        if request.method == "POST":
            id_clasificacion = request.form.get("id_clasificacion")
            descripcion = request.form.get("descripcion")

            if not id_clasificacion:
                flash("Debe seleccionar una clasificación.", "warning")
                return render_template(
                    "documents/archivar_modal.html",
                    doc=doc,
                    clasificaciones=clasificaciones
                )

            # Crear relación en documentacion_clasificacion
            doc_clasif = DocumentacionClasificacion(
                id_documentacion=doc.id,
                id_clasificacion=id_clasificacion,
                #id_usuario_archivador=current_user.id if current_user else None,
                id_usuario_archivador=1,
                descripcion=descripcion,
                fecha_archivado=datetime.now()
            )
            db.session.add(doc_clasif)

            # Cambiar estado del documento
            doc.estado = "Archivado"
            doc.fecha_archivado = datetime.now()
            db.session.commit()

            flash(f"El documento HR#{doc.num_hr} fue archivado correctamente.", "success")
            return redirect(url_for("pendientes.list_pendientes"))

        # Si solo se accede por GET, mostrar formulario modal
        return render_template(
            "documents/archivar_modal.html",
            doc=doc,
            clasificaciones=clasificaciones
        )
