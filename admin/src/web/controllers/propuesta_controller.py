from flask import Blueprint, render_template
validacion = Blueprint("validacion", __name__)
@validacion.route("/validacion_propuestas")
def validacion_propuestas():
    return render_template("validacion_propuestas.html")