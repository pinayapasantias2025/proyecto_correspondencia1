from app.extensions import db

class User(db.Model):
    __tablename__ = "usuario"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    usuario = db.Column(db.String(50), unique=True, nullable=False)  # nombre de usuario
    direccion = db.Column(db.String(200))
    email = db.Column(db.String(120), unique=True, nullable=False)
    clave = db.Column(db.String(200), nullable=False)  # contraseña encriptada
    rol_usuario = db.Column(db.String(50), default="funcionario")
    foto_perfil = db.Column(db.String(150), default="user.png")

    # Relaciones
    notificaciones = db.relationship("Notificacion", back_populates="usuario", cascade="all, delete-orphan")
    documentaciones = db.relationship("Documentacion", back_populates="usuario")

    def __repr__(self):
        return f"<User {self.usuario} ({self.rol_usuario})>"
