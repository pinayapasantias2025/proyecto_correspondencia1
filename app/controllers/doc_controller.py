from flask import Blueprint, render_template
from app import db
from app.models.Documentacion import Documentacion  # Ajusta al nombre real de tu modelo

doc = Blueprint('doc', __name__)

@doc.route('/documentos')
def list():
    documentos = Documentacion.query.order_by(Documentacion.id.desc()).all()
    return render_template('documents/list.html', documentos=documentos)
