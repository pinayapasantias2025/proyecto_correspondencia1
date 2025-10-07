import os

class Config:
    # Clave secreta para sesiones y CSRF
    SECRET_KEY = os.environ.get("SECRET_KEY") or "clave-secreta-123"

    # Conexión a MySQL (ajusta usuario, contraseña y base)
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get("DATABASE_URL")
        or "mysql+pymysql://root:@localhost/correspondenciadb"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Opcional: configuración de correo (para notificaciones)
    MAIL_SERVER = "smtp.gmail.com"
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get("MAIL_USER")     # tu correo
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD") # tu contraseña o app password

    # Opcional: configuración de paginación
    ITEMS_PER_PAGE = 10


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"  # BD temporal para pruebas
