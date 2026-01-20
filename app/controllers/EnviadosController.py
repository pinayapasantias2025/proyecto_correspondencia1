from flask import render_template, request, redirect, url_for, flash, session
from app.models.Documentacion import Documentacion
from app.models.Division import Division
from app.models.Subdivision import Subdivision
from app.models.Instruccion import Instruccion
from app.models.User import User
from app.extensions import db
from datetime import datetime
from flask import send_file, flash, redirect, url_for
import os
from app.utils.hoja_ruta_generator import generar_hoja_ruta_word

from app.utils.hoja_ruta_pdf import generar_hoja_ruta_pdf

from app.utils.decorators import login_required


class EnviadosController:
    
    # -----------------------
    # LISTAR DOCUMENTOS ENVIADOS
    # -----------------------
    @staticmethod
    @login_required
    def list_enviados():
        usuario_actual_id = session.get("usuario_id") #usuario actual

        documentos = Documentacion.query.filter_by(estado='No_Recibido', id_user_rem=usuario_actual_id).order_by(Documentacion.id.desc()).all()
        return render_template("documents/list_enviados.html", documentos=documentos)




    # -----------------------
    # IMPRIMIR DOCUMENTO
    # -----------------------
    @staticmethod
    @login_required
    def imprimir(doc_id):
        doc = Documentacion.query.get_or_404(doc_id)
        instrucciones = doc.instrucciones  # relación many-to-many
        return render_template("documents/imprimir.html", doc=doc, instrucciones=instrucciones)

    
    # -----------------------
    # DESCARGAR HOJA DE RUTA WORD
    # -----------------------
    @staticmethod
    @login_required
    def generar_word(doc_id):
        doc = Documentacion.query.get_or_404(doc_id)

        try:
            archivo_generado = generar_hoja_ruta_word(doc)
            flash("✅ Documento Word generado exitosamente.", "success")

            # Si quieres que el usuario lo descargue manualmente desde una carpeta pública:
            nombre_archivo = os.path.basename(archivo_generado)
            flash(f"📄 Archivo disponible: {nombre_archivo}", "info")

            return redirect(url_for("doc.list"))  # o 'enviados.list_enviados'
        except Exception as e:
            flash(f"❌ Error al generar el documento Word: {str(e)}", "danger")
            return redirect(url_for("doc.list"))

    
    
    # -----------------------
    # DERIVAR COPIA DEL DOCUMENTO
    # -----------------------
    @staticmethod
    @login_required
    def derivar_copia(doc_id):
        doc = Documentacion.query.get_or_404(doc_id)
        divisiones = Division.query.all()

        if request.method == "POST":
            division_id = request.form.get("division")
            subdivision_id = request.form.get("subdivision")

            division = Division.query.get(division_id)
            subdivision = Subdivision.query.get(subdivision_id)

            if not division or not subdivision:
                flash("Debe seleccionar división y subdivisión.", "warning")
                return redirect(request.referrer)

            username_destino = f"{division.nombre}{subdivision.nombre}"
            usuario = User.query.filter_by(nombre=username_destino).first()

            if not usuario:
                flash("No se encontró usuario destino.", "danger")
                return redirect(request.referrer)

            # Número base
            base_num_hr = doc.num_hr.split("-C")[0]

            contador = 1
            nuevo_num_hr = f"{base_num_hr}-C{contador}"

            while Documentacion.query.filter_by(num_hr=nuevo_num_hr).first():
                contador += 1
                nuevo_num_hr = f"{base_num_hr}-C{contador}"

            usuario_actual_id = session.get("usuario_id")

            copia = Documentacion(
                num_hr=nuevo_num_hr,
                cite=doc.cite,
                asunto=doc.asunto,
                estado="No_Recibido",
                plazo_maximo=doc.plazo_maximo,
                tipo_doc=doc.tipo_doc,
                id_user_rem=usuario_actual_id,
                id_usuario=usuario.id,
                fecha_registro=datetime.now(),
                remitente=doc.remitente,
                codigo_ventanilla=doc.codigo_ventanilla,
                id_subdivision=subdivision.id
            )

            try:
                db.session.add(copia)
                db.session.commit()
                flash(f"✅ Copia derivada correctamente como {nuevo_num_hr}", "success")
            except Exception as e:
                db.session.rollback()
                flash(f"❌ Error al crear la copia: {str(e)}", "danger")

            return redirect(url_for("enviados.list_enviados"))

        return render_template("documents/derivar_copia.html", doc=doc, divisiones=divisiones)

    # -----------------------
    # CANCELAR DOCUMENTO
    # -----------------------
    @staticmethod
    @login_required
    def cancelar(doc_id):
        doc = Documentacion.query.get_or_404(doc_id)
        doc.estado = "Anulado"
        db.session.commit()
        flash(f"❌ Hoja de ruta HR#{doc.num_hr} cancelada correctamente", "info")
        return redirect(url_for("enviados.list_enviados"))

# -----------------------
# EDITAR DOCUMENTO (HOJA DE RUTA)
# -----------------------
    @staticmethod
    @login_required
    def editar(doc_id):
        doc = Documentacion.query.get_or_404(doc_id)
        divisiones = Division.query.all()

        subdivisiones = Subdivision.query.filter_by(
            id_division=doc.subdivision.id_division
        ).all() if doc.subdivision else []

        # 🔹 TODAS las instrucciones disponibles
        instrucciones = Instruccion.query.all()

        # 🔹 IDs de instrucciones ya asignadas al documento
        instrucciones_doc = [i.id for i in doc.instrucciones]

        if request.method == "POST":
            # ====== DATOS DEL FORMULARIO ======
            num_hr_original = doc.num_hr
            nuevo_num_hr = request.form.get("num_hr", "").strip()
            fecha_registro = request.form.get("fecha_registro")

            doc.remitente = request.form.get("remitente")
            doc.codigo_ventanilla = request.form.get("codigo_ventanilla") or None
            doc.cite = request.form.get("cite") or None
            doc.asunto = request.form.get("asunto")
            doc.id_subdivision = request.form.get("subdivision") or None

            # ====== VALIDACIÓN DE DUPLICADOS (CORREGIDA) ======
            if nuevo_num_hr != num_hr_original:
                existe = Documentacion.query.filter(
                    Documentacion.num_hr == nuevo_num_hr,
                    Documentacion.id != doc.id      # 👈 excluye el registro actual
                ).first()

                if existe:
                    flash("⚠️ El número de hoja de ruta ya existe.", "warning")
                    return redirect(request.url)

            # ====== ASIGNACIÓN SEGURA ======
            doc.num_hr = nuevo_num_hr

            if fecha_registro:
                doc.fecha_registro = datetime.strptime(fecha_registro, "%Y-%m-%d")

            # ====== ACTUALIZAR INSTRUCCIONES ======
            nuevas_instrucciones_ids = request.form.getlist("instrucciones")

            doc.instrucciones = Instruccion.query.filter(
                Instruccion.id.in_(nuevas_instrucciones_ids)
            ).all()

            # ====== GUARDAR CAMBIOS ======
            try:
                db.session.commit()
                flash("✅ Hoja de ruta actualizada correctamente.", "success")
                return redirect(url_for("enviados.list_enviados"))
            except Exception as e:
                db.session.rollback()
                flash(f"❌ Error al actualizar: {str(e)}", "danger")

        return render_template(
            "documents/editar.html",
            doc=doc,
            divisiones=divisiones,
            subdivisiones=subdivisiones,
            instrucciones=instrucciones,
            instrucciones_doc=instrucciones_doc
        )

    # -----------------------
    # DESCARGAR HOJA DE RUTA PDF
    # -----------------------
    @staticmethod
    @login_required
    def generar_pdf(doc_id):
        doc = Documentacion.query.get_or_404(doc_id)

        try:
            pdf_path = generar_hoja_ruta_pdf(doc)
            return send_file(
                pdf_path,
                as_attachment=False,   # <-- Esto hace que se abra en ventana nueva
                mimetype='application/pdf'
            )
        except Exception as e:
            flash(f"❌ Error al generar el PDF: {str(e)}", "danger")
            return redirect(url_for("enviados.list_enviados"))