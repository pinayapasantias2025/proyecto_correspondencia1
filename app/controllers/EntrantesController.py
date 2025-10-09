from flask import render_template, redirect, url_for, flash
from app.models.Documentacion import Documentacion
from app import db

class EntrantesController:
    @staticmethod
    def list_entrantes():
        documentos = Documentacion.query.filter_by(estado='No_Recibido').all()
        return render_template('documents/list_entrantes.html', documentos=documentos)

    @staticmethod
    def recibir_documento(id):
        doc = Documentacion.query.get_or_404(id)
        doc.estado = 'Recibido'
        db.session.commit()
        flash('El documento ha sido marcado como recibido.', 'success')
        return redirect(url_for('entrantes.list_entrantes'))
