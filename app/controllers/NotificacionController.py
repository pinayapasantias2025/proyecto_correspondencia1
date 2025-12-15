# app/controllers/NotificacionController.py
from datetime import datetime
from app.extensions import db
from app.models.Notificacion import Notificacion
from app.models.Documentacion import Documentacion
from sqlalchemy.orm import contains_eager
from sqlalchemy import func, and_
from app import socketio  #  ahora importamos desde app/__init__.py
from flask import send_file, flash, render_template

def crear_notificacion(mensaje, id_documentacion, id_usuario):
    """Crea una notificación y la emite en tiempo real"""
    nueva = Notificacion(
        mensaje=mensaje,
        fecha=datetime.now(),
        id_documentacion=id_documentacion,
        id_usuario=id_usuario
    )

    db.session.add(nueva)
    db.session.commit()

    # ✅ Enviar evento en tiempo real
    socketio.emit(
        "alerta_documento",
        {"mensaje": mensaje, "usuario": id_usuario},
        namespace="/"
    )
    print(f"🔔 Notificación emitida: {mensaje}")
    flash(f"📄 Archivo disponible: {mensaje}")

def listar_notificaciones():
    """
    Lista solo la notificación más reciente por documento
    y carga los datos del documento para el modal
    """

    subquery = (
        db.session.query(
            Notificacion.id_documentacion,
            func.max(Notificacion.fecha).label("fecha_max")
        )
        .group_by(Notificacion.id_documentacion)
        .subquery()
    )

    notificaciones_recientes = (
        db.session.query(Notificacion)
        .join(
            subquery,
            and_(
                Notificacion.id_documentacion == subquery.c.id_documentacion,
                Notificacion.fecha == subquery.c.fecha_max
            )
        )
        .join(Documentacion, Notificacion.id_documentacion == Documentacion.id)
        .options(contains_eager(Notificacion.documentacion))
        .order_by(Notificacion.fecha.desc())
        .all()
    )

    return render_template(
        "notificaciones/list.html",
        notificaciones=notificaciones_recientes
    )