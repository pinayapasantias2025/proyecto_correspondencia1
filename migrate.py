from app import db, bcrypt, create_app
from app import create_app
from app.extensions import db
from app.models.User import User
from app.models.Clasificacion import Clasificacion
from app.models.Division import Division
from app.models.Subdivision import Subdivision
from app.models.Instruccion import Instruccion, documentacion_instrucciones
from app.models.Documentacion import Documentacion
from app.models.Notificacion import Notificacion
from sqlalchemy import text   # 🔹 Importar text
from app.models.DocumentacionClasificacion import DocumentacionClasificacion  # ✅ nuevo


# Crear la app
app = create_app()

with app.app_context():
    # 🔹 Desactivar constraints de foreign keys
    #db.session.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
    db.drop_all()
    #db.session.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))
    #db.session.commit()
    #print("⚠️ Todas las tablas eliminadas")

    # 🔹 Crear todas las tablas definidas en los modelos
    db.create_all()
    print("✅ Tablas creadas nuevamente")

    # 🔹 Crear usuario por defecto
    def add_default_user():
        if not User.query.filter_by(usuario="admin").first():
            user = User(
                nombre="Administrador",
                usuario="admin",
                direccion="Sin direccion",
                email="admin@mail.com",
                clave=bcrypt.generate_password_hash("admin123").decode("utf-8"),
                rol_usuario="admin",
                foto_perfil="user.png"
            )
            db.session.add(user)
            db.session.commit()
            print("👤 Usuario admin creado con éxito")
        else:
            print("ℹ️ Usuario admin ya existe")

    add_default_user()
