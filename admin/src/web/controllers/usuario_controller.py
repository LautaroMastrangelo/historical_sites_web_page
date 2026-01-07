from flask import Blueprint, render_template
usuarios = Blueprint("usuarios", __name__)
@usuarios.route("/Gestion_usuarios")
def Gestion_usuarios():
    return render_template("Gestion_usuarios.html")