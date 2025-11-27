from flask import render_template, request, redirect, url_for, flash, session
from datetime import datetime, timedelta
from app.extensions import db

from app.models.User import User
from app.models.Documentacion import Documentacion
from app.models.Instruccion import Instruccion
from app.models.Division import Division
from app.models.Subdivision import Subdivision

from app.controllers.NotificacionController import crear_notificacion
from app.utils.decorators import login_required


class BuscarController:

    # ============================================
    #   🔎 BUSCAR DOCUMENTOS ENTRANTES
    # ============================================
    @staticmethod
    @login_required
    def buscar_entrantes():
        usuario_actual_id = session.get("usuario_id")

        # Parámetros GET del formulario
        num_hr = request.args.get("num_hr", "").strip()
        cite = request.args.get("cite", "").strip()
        fecha_inicio = request.args.get("fecha_inicio", "")
        fecha_fin = request.args.get("fecha_fin", "")

        # Base Query
        query = Documentacion.query.filter_by(
            #estado='No_Recibido',
            #id_usuario=usuario_actual_id
        )

        # Filtros dinámicos
        if num_hr:
            query = query.filter(Documentacion.num_hr.contains(num_hr))

        if cite:
            query = query.filter(Documentacion.cite.contains(cite))

        # Filtro por fechas
        if fecha_inicio:
            inicio_dt = datetime.strptime(fecha_inicio, "%Y-%m-%d")
            query = query.filter(Documentacion.fecha_registro >= inicio_dt)

        if fecha_fin:
            fin_dt = datetime.strptime(fecha_fin, "%Y-%m-%d")
            fin_dt = fin_dt.replace(hour=23, minute=59, second=59)
            query = query.filter(Documentacion.fecha_registro <= fin_dt)

        documentos = query.order_by(Documentacion.fecha_registro.desc()).all()

        return render_template(
            "documents/buscar_entrantes.html",
            documentos=documentos,
            filtros={
                "num_hr": num_hr,
                "cite": cite,
                "fecha_inicio": fecha_inicio,
                "fecha_fin": fecha_fin
            }
        )

    