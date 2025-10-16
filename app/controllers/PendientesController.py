from flask import render_template, redirect, url_for, flash, request
from datetime import datetime
from app.models.Documentacion import Documentacion
from app.models.Clasificacion import Clasificacion
from app.models.DocumentacionClasificacion import DocumentacionClasificacion
from app.models.Division import Division
from app.models.Subdivision import Subdivision
from app.models.Instruccion import Instruccion
from app.extensions import db


class PendientesController:
    # -----------------------
    # LISTAR DOCUMENTOS PENDIENTES
    # -----------------------
    @staticmethod
    def list_pendientes():
        documentos = Documentacion.query.filter_by(estado='Recibido').all()
        return render_template('documents/list_pendientes.html', documentos=documentos)

    # -----------------------
    # ARCHIVAR DOCUMENTO
    # -----------------------
    @staticmethod
    def archivar_documento(id):
        doc = Documentacion.query.get_or_404(id)
        clasificaciones = Clasificacion.query.all()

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
                id_usuario_archivador=1,  # Ajustar según login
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

        return render_template("documents/archivar_modal.html", doc=doc, clasificaciones=clasificaciones)

    # -----------------------
    # DERIVAR DOCUMENTO (crear nueva hoja pero mismo num_hr)
    # -----------------------
    @staticmethod
    def derivar_documento(doc_id):
        doc_original = Documentacion.query.get_or_404(doc_id)
        divisiones = Division.query.all()
        instrucciones = Instruccion.query.all()

        if request.method == "POST":
            exito, mensaje = PendientesController.crear_derivacion(doc_original, request.form)

            if exito:
                flash(f"📄 Documento derivado correctamente. {mensaje}", "success")
                return redirect(url_for("pendientes.list_pendientes"))
            else:
                flash(mensaje, "danger")

        return render_template(
            "documents/derivar.html",
            doc=doc_original,
            divisiones=divisiones,
            instrucciones=instrucciones
        )

    # -----------------------
    # CREAR NUEVA DERIVACIÓN (reutiliza num_hr)
    # -----------------------
    @staticmethod
    def crear_derivacion(doc_original, form_data):
        """
        Crea una nueva derivación (nuevo registro Documentacion)
        usando el mismo número de hoja de ruta (num_hr)
        """
        try:
            nueva_deriv = Documentacion(
                num_hr=doc_original.num_hr,  # mismo número HR
                cite=form_data.get("cite") or doc_original.cite,
                remitente=form_data.get("remitente") or doc_original.remitente,
                asunto=form_data.get("asunto") or doc_original.asunto,
                codigo_ventanilla=form_data.get("codigo_ventanilla") or doc_original.codigo_ventanilla,
                id_usuario=form_data.get("destino"),
                id_subdivision=form_data.get("subdivision"),
                fecha_registro=datetime.now(),
                plazo_maximo=form_data.get("plazo_maximo") or doc_original.plazo_maximo,
                estado="Derivado",
            )

            # Instrucciones seleccionadas
            instrucciones_ids = form_data.getlist("instrucciones")
            if instrucciones_ids:
                for inst_id in instrucciones_ids:
                    instruccion = Instruccion.query.get(int(inst_id))
                    if instruccion:
                        nueva_deriv.instrucciones.append(instruccion)

            db.session.add(nueva_deriv)
            db.session.commit()
            return True, f"Se creó derivación para HR#{doc_original.num_hr}"

        except Exception as e:
            db.session.rollback()
            return False, f"Error al derivar documento: {str(e)}"

    # -----------------------
    # HISTORIAL DEL DOCUMENTO (todas sus derivaciones)
    # -----------------------
    @staticmethod
    def historial_documento(doc_id):
        doc = Documentacion.query.get_or_404(doc_id)
        historial = Documentacion.query.filter_by(num_hr=doc.num_hr).order_by(Documentacion.fecha_registro.asc()).all()
        return render_template("documents/historial.html", doc=doc, historial=historial)
