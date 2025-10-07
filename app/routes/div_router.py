# app/routes/div_router.py
from flask import Blueprint, jsonify, render_template
from app.models import Division, Subdivision

div_bp = Blueprint("division", __name__, url_prefix="/division")

@div_bp.route("/get_subdivisiones/<int:division_id>")
def get_subdivisiones(division_id):
    subdivisiones = Subdivision.query.filter_by(id_division=division_id).all()
    return jsonify([{"id": s.id, "nombre": s.nombre} for s in subdivisiones])

@div_bp.route("/form")
def form():
    divisiones = Division.query.all()
    return render_template("documents/form.html", divisiones=divisiones)
