from app.extensions import db

class Notificacion(db.Model):
    __tablename__ = "notificacion"

    id = db.Column(db.Integer, primary_key=True)
    mensaje = db.Column(db.String(250), nullable=False)
    fecha = db.Column(db.DateTime, nullable=False)

    id_documentacion = db.Column(db.Integer, db.ForeignKey("documentacion.id"), nullable=False)
    id_usuario = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)

    # Relaciones
    usuario = db.relationship("User", back_populates="notificaciones")
    documentacion = db.relationship("Documentacion", back_populates="notificaciones")

    def __repr__(self):
        return f"<Notificacion {self.mensaje[:20]}...>"
