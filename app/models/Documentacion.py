from app.extensions import db
from app.models.Instruccion import documentacion_instrucciones

class Documentacion(db.Model):
    __tablename__ = "documentacion"

    id = db.Column(db.Integer, primary_key=True)
    num_hr = db.Column(db.String(50), nullable=False)
    cite = db.Column(db.String(100), nullable=False)
    asunto = db.Column(db.String(250), nullable=False)
    estado = db.Column(db.String(50), default="pendiente")
    plazo_maximo = db.Column(db.Integer)
    fecha_recepcion = db.Column(db.DateTime, nullable=True)
    fecha_limite = db.Column(db.DateTime, nullable=True)
    dias_restantes = db.Column(db.Integer)
    fecha_registro = db.Column(db.DateTime, nullable=False)
    fecha_derivado = db.Column(db.DateTime)
    fecha_archivado = db.Column(db.DateTime)  # registro general si aplica
    remitente = db.Column(db.String(150))
    firma = db.Column(db.String(150))
    tipo_doc = db.Column(db.String(150))
    id_user_rem = db.Column(db.Integer)
    codigo_ventanilla = db.Column(db.String(50))

    id_usuario = db.Column(db.Integer, db.ForeignKey("usuario.id"))
    id_subdivision = db.Column(db.Integer, db.ForeignKey("subdivision.id"))

    # Relaciones
    usuario = db.relationship("User", back_populates="documentaciones")
    subdivision = db.relationship("Subdivision", back_populates="documentaciones")

    # Instrucciones (N:M)
    instrucciones = db.relationship(
        "Instruccion",
        secondary=documentacion_instrucciones,
        back_populates="documentaciones"
    )

    # Notificaciones (1:N)
    notificaciones = db.relationship(
        "Notificacion",
        back_populates="documentacion",
        cascade="all, delete-orphan"
    )

    # Clasificaciones (N:M con datos extra)
    clasificaciones_asociadas = db.relationship(
        "DocumentacionClasificacion",
        back_populates="documento",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Documentacion {self.num_hr}>"
