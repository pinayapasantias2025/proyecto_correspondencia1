from flask import render_template, request, redirect, url_for, flash, session
from app.models.User import User
from app.extensions import db, bcrypt


class AuthController:
    # -----------------------
    # LOGIN
    # -----------------------
    @staticmethod
    def login():
        if request.method == "POST":
            usuario = request.form["usuario"]
            password = request.form["password"]

            user = User.query.filter_by(usuario=usuario).first()
            if user and bcrypt.check_password_hash(user.clave, password):
                session["usuario"] = user.usuario       # nombre o username
                session["usuario_id"] = user.id        # ID numérico (IMPORTANTE)
                session["nombre"] = user.nombre       # nombre o username
                flash(f"✅ Bienvenido {user.usuario}")
                return redirect(url_for("main.index"))
            else:
                flash("❌ Credenciales inválidas")
        return render_template("auth/login.html")

    # -----------------------
    # LOGOUT
    # -----------------------
    @staticmethod
    def logout():
        session.pop("usuario", None)
        session.pop("usuario_id", None)
        flash("Sesión cerrada")
        return redirect(url_for("auth.login"))

    # -----------------------
    # CREATE (Registrar usuario)
    # -----------------------
    @staticmethod
    def register():
        if request.method == "POST":
            usuario = request.form["usuario"]
            email = request.form["email"]
            password = request.form["password"]

            # Verificar si ya existe usuario o correo
            if User.query.filter_by(usuario=usuario).first():
                flash("⚠️ El usuario ya existe")
                return redirect(url_for("auth.register"))
            if User.query.filter_by(email=email).first():
                flash("⚠️ El correo ya está registrado")
                return redirect(url_for("auth.register"))

            hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")
            nuevo_user = User(
                nombre=request.form.get("nombre", ""),
                usuario=usuario,
                direccion=request.form.get("direccion", ""),
                email=email,
                clave=hashed_pw,
                rol_usuario=request.form.get("rol_usuario", "funcionario"),
                foto_perfil="user.png"
            )
            db.session.add(nuevo_user)
            db.session.commit()
            flash("✅ Usuario registrado con éxito")
            return redirect(url_for("auth.login"))

        return render_template("auth/register.html")

    # -----------------------
    # READ (Listar usuarios)
    # -----------------------
    @staticmethod
    def list_users():
        usuarios = User.query.all()
        return render_template("auth/list_users.html", usuarios=usuarios)

    # -----------------------
    # UPDATE (Editar usuario)
    # -----------------------
    @staticmethod
    def edit_user(user_id):
        user = User.query.get_or_404(user_id)
        if request.method == "POST":
            user.nombre = request.form["nombre"]
            user.direccion = request.form["direccion"]
            user.email = request.form["email"]
            user.rol_usuario = request.form["rol_usuario"]

            # Si se envía una nueva contraseña
            if request.form.get("password"):
                user.clave = bcrypt.generate_password_hash(
                    request.form["password"]
                ).decode("utf-8")

            db.session.commit()
            flash("✅ Usuario actualizado con éxito")
            return redirect(url_for("auth.list_users"))

        return render_template("auth/edit_user.html", user=user)

    # -----------------------
    # DELETE (Eliminar usuario)
    # -----------------------
    @staticmethod
    def delete_user(user_id):
        user = User.query.get_or_404(user_id)
        db.session.delete(user)
        db.session.commit()
        flash("🗑️ Usuario eliminado con éxito")
        return redirect(url_for("auth.list_users"))
