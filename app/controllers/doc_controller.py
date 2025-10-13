from flask import Blueprint, render_template
from app.models.Documentacion import Documentacion
from sqlalchemy.orm import joinedload

doc = Blueprint('doc', __name__)

@doc.route('/documentos')
def list():
    documentos = (
        Documentacion.query
        .options(joinedload(Documentacion.subdivision).joinedload("division"))
        .order_by(Documentacion.id.desc())
        .all()
    )
    return render_template('documents/list.html', documentos=documentos)
