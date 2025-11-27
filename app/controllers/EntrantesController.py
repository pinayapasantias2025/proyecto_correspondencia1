from flask import render_template, redirect, url_for, flash,  session
from app.models.Documentacion import Documentacion
from app import db
from datetime import datetime, timedelta

from app.utils.decorators import login_required


class EntrantesController:
    
    @login_required
    @staticmethod
    def list_entrantes():
        usuario_actual_id = session.get("usuario_id")


        documentos = Documentacion.query.filter_by(estado='No_Recibido', id_usuario=usuario_actual_id).all()
        return render_template('documents/list_entrantes.html', documentos=documentos)

    @staticmethod
    @login_required
    def recibir_documento(id):
        doc = Documentacion.query.get_or_404(id)
        doc.estado = 'Recibido'
        doc.fecha_recepcion = datetime.now()
        doc.fecha_limite = doc.fecha_recepcion + timedelta(days=doc.plazo_maximo)
        db.session.commit()

        flash('El documento ha sido marcado como recibido y se ha iniciado el conteo del plazo.', 'success')
        return redirect(url_for('entrantes.list_entrantes'))
    
    @staticmethod
    @login_required
    def recibir_doc(id):
        doc = Documentacion.query.get_or_404(id)
        doc.estado = 'Recibido'
        doc.fecha_recepcion = datetime.now()
        doc.fecha_limite = doc.fecha_recepcion + timedelta(days=doc.plazo_maximo)
        db.session.commit()

        flash('El documento ha sido marcado como recibido y se ha iniciado el conteo del plazo.', 'success')
        return redirect(url_for('doc.list'))