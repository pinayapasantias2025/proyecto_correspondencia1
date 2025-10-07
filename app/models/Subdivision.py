from app.extensions import db

class Subdivision(db.Model):
    __tablename__ = "subdivision"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)

    id_division = db.Column(db.Integer, db.ForeignKey("division.id"), nullable=False)

    # Relaciones
    division = db.relationship("Division", back_populates="subdivisiones")
    documentaciones = db.relationship("Documentacion", back_populates="subdivision")

    def __repr__(self):
        return f"<Subdivision {self.nombre}>"
