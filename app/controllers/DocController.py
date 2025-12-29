# app/controllers/DocController.py
from flask import render_template, request, redirect, url_for, flash,  session
from datetime import datetime
from app.extensions import db
from app.models.User import User
from app.models.Documentacion import Documentacion
from app.models.Instruccion import Instruccion

from app.models.Division import Division
from app.models.Subdivision import Subdivision

from app.controllers.NotificacionController import crear_notificacion
from datetime import timedelta

from app.utils.decorators import login_required

@staticmethod
@login_required
def verificar_plazos():
    documentos = Documentacion.query.all()
    for doc in documentos:
        if doc.plazo_maximo and doc.fecha_registro:
            horas_restantes = (doc.fecha_registro + timedelta(days=doc.plazo_maximo) - datetime.now()).total_seconds() / 3600
            if 0 < horas_restantes <= 24:
                mensaje = f"⚠️ guardar mensaje:El documento {doc.num_hr} vence en menos de 24 horas."
                crear_notificacion(mensaje, doc.id, doc.id_usuario) 


def generar_num_hr():
    """Genera un número de Hoja de Ruta secuencial"""
    ultimo = Documentacion.query.order_by(Documentacion.id.desc()).first()
    if ultimo and ultimo.num_hr:
        # ejemplo: HR-0001, HR-0002, ...
        numero = int(ultimo.num_hr.split("-")[1]) + 1
    else:
        numero = 1
    return f"HR-{numero:04d}"

def crear_hoja_ruta(form_data):
    """
    Crea una nueva Hoja de Trámite (Documentacion) a partir del formulario.
    form_data: request.form
    """
    try:
        # 1️⃣ Generar número de hoja de ruta
        num_hr = generar_num_hr()

        # Obtener IDs desde formulario
        id_division = form_data.get("division")
        id_subdivision = form_data.get("subdivision")

        # Buscar división y subdivisión en BD
        division = Division.query.get(id_division)
        subdivision = Subdivision.query.get(id_subdivision)

        id_usuario = None  # Valor por defecto si no se encuentra

        if division and subdivision:
            # Construir el username esperado
            username_destino = f"{division.nombre}{subdivision.nombre}"

            # Buscar al usuario cuyo username coincida
            usuario = User.query.filter_by(nombre=username_destino).first()

            if usuario:
                id_usuario = usuario.id  # ID numérico
            else:
                id_usuario = None  # No encontrado
        else:
            id_usuario = None

        # 2️⃣ Crear objeto Documentacion
        usuario_actual = session.get("nombre")
        usuario_actual_id = session.get("usuario_id")
        nueva_doc = Documentacion(
            num_hr=num_hr,
            cite=form_data.get("cite"),
            #remitente=form_data.get("remitente"),
            remitente=usuario_actual,
            firma=form_data.get("firma"),
            id_user_rem=usuario_actual_id,
            asunto=form_data.get("asunto"),

            codigo_ventanilla=form_data.get("codigo_ventanilla"),
            id_usuario=id_usuario, 
            id_subdivision=form_data.get("subdivision"),
            fecha_registro=datetime.now(),
            plazo_maximo = form_data.get("plazo_maximo"),
            #plazo_maximo=5,
            estado="No_Recibido",
            tipo_doc=form_data.get("tipo_documento") 
        )

        # 3️⃣ Agregar instrucciones seleccionadas
        instrucciones_ids = form_data.getlist("instrucciones")
        if instrucciones_ids:
            for inst_id in instrucciones_ids:
                instruccion = Instruccion.query.get(int(inst_id))
                if instruccion:
                    nueva_doc.instrucciones.append(instruccion)

        # 4️⃣ Guardar en la base de datos
        db.session.add(nueva_doc)
        db.session.commit()
        return True, f"Hoja de ruta creada exitosamente con N° {num_hr}"

    except Exception as e:
        db.session.rollback()
        return False, f"Error al crear hoja de ruta: {str(e)}"


