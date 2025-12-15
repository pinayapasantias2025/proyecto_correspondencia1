from flask import render_template, session
from app.models.Documentacion import Documentacion
from app import db
from sqlalchemy import extract, func, case
from datetime import datetime
from app.utils.decorators import login_required

class EstadisticaController:

    @staticmethod
    @login_required
    def ver_estadisticas():
        usuario_actual_id = session.get("usuario_id")

        entrantes  = Documentacion.query.filter_by(id_usuario=usuario_actual_id, estado="No_Recibido").count()
        pendientes = Documentacion.query.filter_by(id_usuario=usuario_actual_id, estado="Recibido").count()
        enviados   = Documentacion.query.filter_by(id_user_rem=usuario_actual_id, estado="No_Recibido").count()
        archivados = Documentacion.query.filter_by(id_usuario=usuario_actual_id, estado="Archivado").count()

        # === QUINCENAS ===
        quincenas = db.session.query(
            extract('year', Documentacion.fecha_registro).label('anio'),
            extract('month', Documentacion.fecha_registro).label('mes'),
            case(
                (extract('day', Documentacion.fecha_registro) <= 15, 1),
                else_=2
            ).label('quincena'),
            func.count().label('cantidad')
        ).group_by('anio', 'mes', 'quincena').order_by('anio', 'mes', 'quincena').all()

        labels_quincena = [f"{int(q.mes)}/{int(q.anio)} - Q{q.quincena}" for q in quincenas]
        values_quincena = [q.cantidad for q in quincenas]

        # === MESES ===
        meses = db.session.query(
            extract('year', Documentacion.fecha_registro).label('anio'),
            extract('month', Documentacion.fecha_registro).label('mes'),
            func.count().label('cantidad')
        ).group_by('anio', 'mes').order_by('anio', 'mes').all()

        labels_meses = [f"{int(m.mes)}/{int(m.anio)}" for m in meses]
        values_meses = [m.cantidad for m in meses]

        return render_template(
            "index.html",
            entrantes=entrantes,
            pendientes=pendientes,
            enviados=enviados,
            archivados=archivados,
            labels_quincena=labels_quincena,
            values_quincena=values_quincena,
            labels_meses=labels_meses,
            values_meses=values_meses
        )
    
    @staticmethod
    @login_required
    def estadisticas():
            usuario_actual_id = session.get("usuario_id")

            entrantes  = Documentacion.query.filter_by(id_usuario=usuario_actual_id, estado="No_Recibido").count()
            pendientes = Documentacion.query.filter_by(id_usuario=usuario_actual_id, estado="Recibido").count()
            enviados   = Documentacion.query.filter_by(id_user_rem=usuario_actual_id, estado="No_Recibido").count()
            archivados = Documentacion.query.filter_by(id_usuario=usuario_actual_id, estado="Archivado").count()

            # === QUINCENAS ===
            quincenas = db.session.query(
                extract('year', Documentacion.fecha_registro).label('anio'),
                extract('month', Documentacion.fecha_registro).label('mes'),
                case(
                    (extract('day', Documentacion.fecha_registro) <= 15, 1),
                    else_=2
                ).label('quincena'),
                func.count().label('cantidad')
            ).group_by('anio', 'mes', 'quincena').order_by('anio', 'mes', 'quincena').all()

            labels_quincena = [f"{int(q.mes)}/{int(q.anio)} - Q{q.quincena}" for q in quincenas]
            values_quincena = [q.cantidad for q in quincenas]

            # === MESES ===
            meses = db.session.query(
                extract('year', Documentacion.fecha_registro).label('anio'),
                extract('month', Documentacion.fecha_registro).label('mes'),
                func.count().label('cantidad')
            ).group_by('anio', 'mes').order_by('anio', 'mes').all()

            labels_meses = [f"{int(m.mes)}/{int(m.anio)}" for m in meses]
            values_meses = [m.cantidad for m in meses]

            return render_template(
                "estadistica/estadisticas.html",
                entrantes=entrantes,
                pendientes=pendientes,
                enviados=enviados,
                archivados=archivados,
                labels_quincena=labels_quincena,
                values_quincena=values_quincena,
                labels_meses=labels_meses,
                values_meses=values_meses
            )
