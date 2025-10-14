from app.extensions import db

class Clasificacion(db.Model):
    __tablename__ = "clasificacion"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.String(200))

    # Relación N:M con Documentacion (a través de tabla intermedia)
    documentos_asociados = db.relationship(
        "DocumentacionClasificacion",
        back_populates="clasificacion",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Clasificacion {self.nombre}>"
