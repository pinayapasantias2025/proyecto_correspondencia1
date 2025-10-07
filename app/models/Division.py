from app.extensions import db

class Division(db.Model):
    __tablename__ = "division"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.String(200))

    # Relaciones
    subdivisiones = db.relationship("Subdivision", back_populates="division", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Division {self.nombre}>"
