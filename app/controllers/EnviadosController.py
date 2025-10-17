from flask import render_template, request, redirect, url_for, flash
from app.models.Documentacion import Documentacion
from app.models.Division import Division
from app.models.Subdivision import Subdivision
from app.extensions import db
from datetime import datetime


class EnviadosController:
    # -----------------------
    # LISTAR DOCUMENTOS ENVIADOS
    # -----------------------
    @staticmethod
    def list_enviados():
        documentos = Documentacion.query.filter_by(estado='No_Recibido').order_by(Documentacion.id.desc()).all()
        return render_template("documents/list_enviados.html", documentos=documentos)




    # -----------------------
    # IMPRIMIR DOCUMENTO
    # -----------------------
    @staticmethod
    def imprimir(doc_id):
        doc = Documentacion.query.get_or_404(doc_id)
        instrucciones = doc.instrucciones  # relación many-to-many
        return render_template("documents/imprimir.html", doc=doc, instrucciones=instrucciones)

    # -----------------------
    # DERIVAR COPIA DEL DOCUMENTO
    # -----------------------
    @staticmethod
    def derivar_copia(doc_id):
        doc = Documentacion.query.get_or_404(doc_id)
        divisiones = Division.query.all()

        if request.method == "POST":
            id_division = request.form.get("division")
            id_subdivision = request.form.get("subdivision")

            if not id_subdivision:
                flash("⚠️ Debe seleccionar una subdivisión antes de derivar la copia.", "warning")
                return redirect(url_for("enviados.derivar_copia", doc_id=doc.id))

            # Obtener el número base (sin el sufijo -C)
            base_num_hr = doc.num_hr.split("-C")[0]

            # Buscar el siguiente número de copia disponible
            contador = 1
            nuevo_num_hr = f"{base_num_hr}-C{contador}"

            while Documentacion.query.filter_by(num_hr=nuevo_num_hr).first():
                contador += 1
                nuevo_num_hr = f"{base_num_hr}-C{contador}"

            # Crear la copia derivada
            copia = Documentacion(
                num_hr=nuevo_num_hr,
                cite=doc.cite,
                asunto=doc.asunto,
                estado="No_Recibido",
                plazo_maximo=doc.plazo_maximo,
                fecha_registro=datetime.now(),
                remitente=doc.remitente,
                codigo_ventanilla=doc.codigo_ventanilla,
                id_subdivision=id_subdivision,
                id_usuario=doc.id_usuario
            )

            try:
                db.session.add(copia)
                db.session.commit()
                flash(f"✅ Copia derivada correctamente como {nuevo_num_hr}", "success")
            except Exception as e:
                db.session.rollback()
                flash(f"❌ Error al crear la copia: {str(e)}", "danger")

            return redirect(url_for("enviados.list_enviados"))

        # Renderizar formulario de derivación
        return render_template("documents/derivar_copia.html", doc=doc, divisiones=divisiones)

    # -----------------------
    # CANCELAR DOCUMENTO
    # -----------------------
    @staticmethod
    def cancelar(doc_id):
        doc = Documentacion.query.get_or_404(doc_id)
        doc.estado = "Cancelado"
        db.session.commit()
        flash(f"❌ Hoja de ruta HR#{doc.num_hr} cancelada correctamente", "info")
        return redirect(url_for("enviados.list_enviados"))
