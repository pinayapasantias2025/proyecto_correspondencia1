# app/routes/doc_router.py
from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.models.User import User
from app.models.Division import Division
from app.models.Instruccion import Instruccion
from app.models.Notificacion import Notificacion
from app.controllers.DocController import crear_hoja_ruta
from app.controllers.BuscarController import BuscarController
from app.extensions import db
from sqlalchemy import func, and_

doc_bp = Blueprint("doc", __name__, url_prefix="/documents")

@doc_bp.route("/buscar")
def buscar_entrantes():
    return BuscarController.buscar_entrantes()


@doc_bp.route("/form", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        success, message = crear_hoja_ruta(request.form)
        flash(message, "success" if success else "danger")

        if success:
            return redirect(url_for("enviados.list_enviados"))
        else:
            return redirect(url_for("doc.create"))

    usuarios = User.query.all()
    divisiones = Division.query.all()
    instrucciones = Instruccion.query.all()

    return render_template(
        "documents/form.html",
        usuarios=usuarios,
        divisiones=divisiones,
        instrucciones=instrucciones
    )

@doc_bp.route("/list")
def list():
    from app.models.Documentacion import Documentacion
    documentos = Documentacion.query.order_by(Documentacion.fecha_registro.desc()).all()
    
    subquery = (
        db.session.query(
            Notificacion.id_documentacion,
            func.max(Notificacion.fecha).label("fecha_max")
        )
        .group_by(Notificacion.id_documentacion)
        .subquery()
    )

    notificaciones = (
        db.session.query(Notificacion)
        .join(
            subquery,
            and_(
                Notificacion.id_documentacion == subquery.c.id_documentacion,
                Notificacion.fecha == subquery.c.fecha_max
            )
        )
        .order_by(Notificacion.fecha.desc())
        .all()
    )

    return render_template("documents/list.html", documentos=documentos, notificaciones=notificaciones)
