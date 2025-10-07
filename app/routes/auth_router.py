from flask import Blueprint
from app.controllers.AuthController import AuthController

# Blueprint para autenticación y gestión de usuarios
auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

# Login y logout
auth_bp.route("/login", methods=["GET", "POST"])(AuthController.login)
auth_bp.route("/logout")(AuthController.logout)

# Registro de usuario
auth_bp.route("/register", methods=["GET", "POST"])(AuthController.register)

# Listar todos los usuarios
auth_bp.route("/users")(AuthController.list_users)

# Editar usuario
auth_bp.route("/users/edit/<int:user_id>", methods=["GET", "POST"])(AuthController.edit_user)

# Eliminar usuario
auth_bp.route("/users/delete/<int:user_id>")(AuthController.delete_user)
