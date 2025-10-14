from app.extensions import db

class DocumentacionClasificacion(db.Model):
    __tablename__ = "documentacion_clasificacion"

    id = db.Column(db.Integer, primary_key=True)
    id_documentacion = db.Column(db.Integer, db.ForeignKey("documentacion.id"))
    id_clasificacion = db.Column(db.Integer, db.ForeignKey("clasificacion.id"))
    id_usuario_archivador = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=True)
    descripcion = db.Column(db.Text)
    fecha_archivado = db.Column(db.DateTime)

    # Relaciones
    documento = db.relationship("Documentacion", back_populates="clasificaciones_asociadas")
    clasificacion = db.relationship("Clasificacion", back_populates="documentos_asociados")
    usuario_archivador = db.relationship("User")

    def __repr__(self):
        return f"<DocClasif Doc:{self.id_documentacion} -> Clasif:{self.id_clasificacion}>"
