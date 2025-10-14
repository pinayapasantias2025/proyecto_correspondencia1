from flask import render_template, request, redirect, url_for, flash
from app.models.Documentacion import Documentacion
from app.extensions import db

class EnviadosController:
    # -----------------------
    # LISTAR DOCUMENTOS ENVIADOS
    # -----------------------
    @staticmethod
    def list_enviados():
        documentos = Documentacion.query.order_by(Documentacion.id.desc()).all()
        return render_template("documents/list_enviados.html", documentos=documentos)

    # -----------------------
    # IMPRIMIR DOCUMENTO
    # -----------------------
    @staticmethod
    def imprimir(doc_id):
        doc = Documentacion.query.get_or_404(doc_id)
        # Aquí podrías generar un PDF o mostrar una vista imprimible
        return render_template("documents/imprimir.html", doc=doc)

    # -----------------------
    # DERIVAR COPIA DEL DOCUMENTO
    # -----------------------
    @staticmethod
    def derivar_copia(doc_id):
        doc = Documentacion.query.get_or_404(doc_id)
        if request.method == "POST":
            nueva_division = request.form["division"]
            nueva_subdivision = request.form["subdivision"]

            # Crear una copia del documento
            copia = Documentacion(
                num_hr=doc.num_hr,
                cite=doc.cite,
                referencia=doc.referencia,
                fecha_registro=doc.fecha_registro,
                remitente=doc.remitente,
                destinatario=doc.destinatario,
                estado="Derivado (Copia)",
                division=nueva_division,
                subdivision=nueva_subdivision
            )
            db.session.add(copia)
            db.session.commit()
            flash(f"📄 Copia derivada correctamente a {nueva_division}/{nueva_subdivision}")
            return redirect(url_for("enviados.list_enviados"))

        return render_template("enviados/derivar_copia.html", doc=doc)

    # -----------------------
    # CANCELAR DOCUMENTO
    # -----------------------
    @staticmethod
    def cancelar(doc_id):
        doc = Documentacion.query.get_or_404(doc_id)
        doc.estado = "Cancelado"
        db.session.commit()
        flash(f"❌ Hoja de ruta HR#{doc.num_hr} cancelada correctamente")
         # 🔁 Volver a la lista existente (documents/list.html)
        return redirect(url_for("enviados.list_enviados"))

