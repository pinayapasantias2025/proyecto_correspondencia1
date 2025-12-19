from app import bcrypt, create_app
from app.extensions import db
from app.models.User import User
from app.models.Clasificacion import Clasificacion
from app.models.Division import Division
from app.models.Subdivision import Subdivision
from app.models.Instruccion import Instruccion
from app.models.DocumentacionClasificacion import DocumentacionClasificacion
from sqlalchemy import text

# Crear la app
app, socketio = create_app()

with app.app_context():
    # 🔹 Reiniciar la base de datos
    db.drop_all()
    db.create_all()
    print("✅ Tablas creadas nuevamente")

    # ==========================================================
    #  1. Usuario administrador
    # ==========================================================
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
        print("👤 Usuario admin creado con éxito")
    else:
        print("ℹ Usuario admin ya existe")

    # ==========================================================
    #  2. Clasificaciones
    # ==========================================================
    clasificaciones = [
        Clasificacion(nombre="Archivo1", descripcion="Documentos generales recibidos y enviados."),
        Clasificacion(nombre="Archivo2", descripcion="Correspondencia interna entre divisiones."),
        Clasificacion(nombre="Archivo3", descripcion="Notificaciones y resoluciones archivadas.")
    ]
    db.session.add_all(clasificaciones)
    print(" Clasificaciones agregadas")

    # ==========================================================
    #  3. Divisiones
    # ==========================================================
    divisiones = [
        Division(id=1, nombre="Jefe de Personal", descripcion="Encargado de la administración de personal"),
        Division(id=2, nombre="Secretaría", descripcion="Gestión administrativa y de documentación"),
        Division(id=3, nombre="Asesoría Jurídica", descripcion="Asistencia legal y normativa"),
        Division(id=4, nombre="Sección PPOO-POA", descripcion="Planificación y organización de actividades"),
        Division(id=5, nombre="División Financiera", descripcion="Gestión financiera de la institución"),
        Division(id=6, nombre="División de Bienes", descripcion="Administración de activos e infraestructura"),
        Division(id=7, nombre="División de Logística", descripcion="Gestión logística y de recursos"),
        Division(id=8, nombre="División Telemática", descripcion="Soporte tecnológico y de comunicaciones")
    ]
    db.session.add_all(divisiones)
    print(" Divisiones agregadas")

    # ==========================================================
    # 🔸 4. Subdivisiones
    # ==========================================================
    subdivisiones = [
        # Jefe de Personal
        Subdivision(id=1, nombre="Sin Subdivisión", id_division=1),

        # Secretaría
        Subdivision(id=2, nombre="Sin Subdivisión", id_division=2),

        # Asesoría Jurídica
        Subdivision(id=3, nombre="Sin Subdivisión", id_division=3),

        # Sección PPOO-POA
        Subdivision(id=4, nombre="Sin Subdivisión", id_division=4),

        # División Financiera
        Subdivision(id=5, nombre="Sec.Presupuesto", id_division=5),
        Subdivision(id=6, nombre="Sec.Contabilidad", id_division=5),
        Subdivision(id=7, nombre="Sec.Tesorería", id_division=5),
        Subdivision(id=8, nombre="Sec.Adquisiciones", id_division=5),

        # División de Bienes
        Subdivision(id=9, nombre="Sec.Activos Fijos", id_division=6),
        Subdivision(id=10, nombre="Sec.Infraestructura", id_division=6),

        # División de Logística
        Subdivision(id=11, nombre="Sec.Vales de Gasolina", id_division=7),
        Subdivision(id=12, nombre="Sec.Transportes", id_division=7),
        Subdivision(id=13, nombre="Sec.Servicios Generales", id_division=7),
        Subdivision(id=14, nombre="Sec.Armamento y Equipo Policial", id_division=7),

        # División Telemática
        Subdivision(id=15, nombre="Sec.Análisis de Sistemas", id_division=8),
        Subdivision(id=16, nombre="Sec.Soporte Técnico", id_division=8),
        Subdivision(id=17, nombre="Sec.Mantenimiento de Comunicaciones", id_division=8)
    ]
    db.session.add_all(subdivisiones)
    print(" Subdivisiones agregadas")

    # ==========================================================
    #  5. Instrucciones
    # ==========================================================
    instrucciones = [
        "Urgente", "Revisar", "Informar", "Analizar", "Coordinar", "Verificar", "Proceder",
        "De acuerdo a Reglamento", "Dar curso", "Elaborar Oficio", "Para el fin solicitado",
        "Transcribir", "Asistir", "Archivar", "A conocimiento de", "Para fines consiguientes",
        "Ver posibilidades", "Dar estricto cumplimiento", "Si-No procede",
        "Tomar nota y previsiones", "Sugerir", "Certificar", "Tomar nota", "Otras disposiciones"
    ]
    db.session.add_all([Instruccion(nom_inst=inst) for inst in instrucciones])
    print(" Instrucciones agregadas")

    # ==========================================================
    #  Usuarios Institucionales (Nombres exactos)
    # ==========================================================
    import random
    import string

    def generar_usuario():
        return ''.join(random.choices(string.ascii_lowercase, k=4))


    lista_nombres = [
        "Jefe de PersonalSin Subdivisión",
        "SecretaríaSin Subdivisión",
        "Asesoría JurídicaSin Subdivisión",
        "Sección PPOO-POASin Subdivisión",

        "División FinancieraSec.Presupuesto",
        "División FinancieraSec.Contabilidad",
        "División FinancieraSec.Tesorería",
        "División FinancieraSec.Adquisiciones",

        "División de BienesSec.Activos Fijos",
        "División de BienesSec.Infraestructura",

        "División de LogísticaSec.Vales de Gasolina",
        "División de LogísticaSec.Transportes",
        "División de LogísticaSec.Servicios Generales",
        "División de LogísticaSec.Armamento y Equipo Policial",

        "División TelemáticaSec.Análisis de Sistemas",
        "División TelemáticaSec.Mantenimiento de Comunicaciones",
        "División TelemáticaSec.Soporte Técnico"
    ]

    for nombre_completo in lista_nombres:
        usuario_gen = generar_usuario()
        clave_gen = f"{usuario_gen}123"

        if not User.query.filter_by(usuario=usuario_gen).first():
            user = User(
                nombre=nombre_completo,                 # ← nombre exactamente como lo pasaste
                usuario=usuario_gen,                    # ← 4 letras generadas
                direccion="Sin dirección",
                email=f"{usuario_gen}@mail.com",
                clave=bcrypt.generate_password_hash(clave_gen).decode("utf-8"),
                rol_usuario="usuario",
                foto_perfil="user.png"
            )
            db.session.add(user)
            print(f"👤 Usuarios creado: {nombre_completo} / {usuario_gen}")
        else:
            print(f"ℹ Usuario existente: {usuario_gen}")

    # ==========================================================
    #  ÚNICO COMMIT FINAL
    # ==========================================================
    db.session.commit()
    print(" Datos insertados correctamente")