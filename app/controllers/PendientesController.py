from flask import render_template, redirect, url_for, flash
from app.models.Documentacion import Documentacion
from app import db

class PendientesController:
    @staticmethod
    def list_pendientes():
        documentos = Documentacion.query.filter_by(estado='Recibido').all()
        return render_template('documents/list_pendientes.html', documentos=documentos)

    @staticmethod
    def archivar_documento(id):
        doc = Documentacion.query.get_or_404(id)
        doc.estado = 'Archivado'
        db.session.commit()
        flash('El documento ha sido marcado como archivado.', 'success')
        return redirect(url_for('pendientes.list_pendientes'))
