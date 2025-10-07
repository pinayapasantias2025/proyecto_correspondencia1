from app.extensions import db

# Tabla intermedia muchos a muchos
documentacion_instrucciones = db.Table(
    "documentacion_instruccion",
    db.Column("id_documentacion", db.Integer, db.ForeignKey("documentacion.id"), primary_key=True),
    db.Column("id_instruccion", db.Integer, db.ForeignKey("instruccion.id"), primary_key=True)
)

class Instruccion(db.Model):
    __tablename__ = "instruccion"

    id = db.Column(db.Integer, primary_key=True)
    nom_inst = db.Column(db.String(100), nullable=False)

    # Relaciones
    documentaciones = db.relationship("Documentacion", secondary=documentacion_instrucciones, back_populates="instrucciones")

    def __repr__(self):
        return f"<Instruccion {self.nom_inst}>"
