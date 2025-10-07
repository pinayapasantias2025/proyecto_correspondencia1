from app.extensions import db

class Clasificacion(db.Model):
    __tablename__ = "clasificacion"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.String(200))

    # Relaciones
    documentaciones = db.relationship("Documentacion", back_populates="clasificacion")

    def __repr__(self):
        return f"<Clasificacion {self.nombre}>"
