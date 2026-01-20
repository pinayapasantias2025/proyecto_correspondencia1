from flask import render_template, redirect, url_for, flash, request, session
from datetime import datetime
from app.models.Documentacion import Documentacion
from app.models.Clasificacion import Clasificacion
from app.models.DocumentacionClasificacion import DocumentacionClasificacion
from app.models.Division import Division
from app.models.Subdivision import Subdivision
from app.models.Instruccion import Instruccion
from app.extensions import db
from app.models.User import User 

from app.utils.decorators import login_required


class PendientesController:
    
    @login_required
    # -----------------------
    # LISTAR DOCUMENTOS PENDIENTES
    # -----------------------
    @staticmethod
    def list_pendientes():
        usuario_actual_id = session.get("usuario_id") #usuario actual
        documentos = Documentacion.query.filter_by(estado='Recibido', id_usuario=usuario_actual_id).all()
        return render_template('documents/list_pendientes.html', documentos=documentos)

    # -----------------------
    # ARCHIVAR DOCUMENTO
    # -----------------------
    @staticmethod
    @login_required
    def archivar_documento(id):
        doc = Documentacion.query.get_or_404(id)
        clasificaciones = Clasificacion.query.all()
        usuario_actual_id = session.get("usuario_id") #usuario actual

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
                id_usuario_archivador=usuario_actual_id,  # Almacenar id_user según login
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
    @login_required
    def derivar_documento(doc_id):
        doc_original = Documentacion.query.get_or_404(doc_id)
        divisiones = Division.query.all()
        instrucciones = Instruccion.query.all()
        usuarios = User.query.all()  #  lista de usuarios para el select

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
            instrucciones=instrucciones,
            usuarios=usuarios
        )

    # -----------------------
    # CREAR NUEVA DERIVACIÓN (reutiliza num_hr)
    # -----------------------
    @staticmethod
    @login_required
    def crear_derivacion(doc_original, form_data):
        """
        Crea una nueva derivación (nuevo registro Documentacion)
        usando el mismo número de hoja de ruta (num_hr)
        """

        # Obtener división y subdivisión del formulario
        id_division = int(form_data.get("division")) if form_data.get("division") else None
        id_subdivision = int(form_data.get("subdivision")) if form_data.get("subdivision") else None


        # Buscar división y subdivisión en BD
        division = Division.query.get(id_division)
        subdivision = Subdivision.query.get(id_subdivision)

        id_user = None  # Usuario destino (nuevo nombre)

        if division and subdivision:
            # Construir username destino (Division + Subdivision)
            username_destino = f"{division.nombre}{subdivision.nombre}"

            # Buscar usuario cuyo nombre coincida
            usuario = User.query.filter_by(nombre=username_destino).first()

            if usuario:
                id_user = usuario.id
            else:
                id_user = None
    
          # Validar si se encontró usuario destino
        if not id_user:
                #return False, "No se encontró un usuario para la división y subdivisión seleccionada."
                return False, "Volver a la pestaña de Tablas."


        try:
           
            # Crear nueva hoja derivada
            usuario_actual = session.get("nombre")
            usuario_actual_id = session.get("usuario_id")
            nueva_deriv = Documentacion(
                num_hr=doc_original.num_hr,
                cite=doc_original.cite,
                remitente=usuario_actual,
                id_user_rem=usuario_actual_id, # ← aquí reemplazamos id_usuario actual por id_user emitente
                id_usuario=id_user,  # ← aquí reemplazamos id_destinatario por id_user
                asunto=doc_original.asunto,
                codigo_ventanilla=doc_original.codigo_ventanilla,
                id_subdivision=form_data.get("subdivision"),
                fecha_registro=datetime.now(),
                plazo_maximo=doc_original.plazo_maximo,
                estado="No_Recibido",
            )

            # Agregar instrucciones seleccionadas
            instrucciones_ids = form_data.getlist("instrucciones")
            if instrucciones_ids:
                for inst_id in instrucciones_ids:
                    instruccion = Instruccion.query.get(int(inst_id))
                    if instruccion:
                        nueva_deriv.instrucciones.append(instruccion)

            # Cambiar estado del documento original
            doc_original.estado = "Derivado"
            doc_original.fecha_derivado = datetime.now()

            db.session.add(nueva_deriv)
            db.session.commit()

            return True, f"Se derivó correctamente la HR#{doc_original.num_hr}"

        except Exception as e:
            db.session.rollback()
            return False, f"Error al derivar documento: {str(e)}"


    # -----------------------
    # HISTORIAL DEL DOCUMENTO (todas sus derivaciones)
    # -----------------------
    @staticmethod
    @login_required
    def historial_documento(doc_id):
        doc = Documentacion.query.get_or_404(doc_id)
        historial = Documentacion.query.filter_by(num_hr=doc.num_hr).order_by(Documentacion.fecha_registro.asc()).all()
        return render_template("documents/historial.html", doc=doc, historial=historial)
