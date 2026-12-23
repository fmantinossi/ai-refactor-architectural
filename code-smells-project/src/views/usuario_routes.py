from flask import Blueprint, request

from src.controllers import usuario_controller as ctrl
from src.middlewares.auth import admin_required, self_or_admin_required
from src.views.helpers import respond

bp = Blueprint("usuarios", __name__)


@bp.get("/usuarios")
@admin_required
def listar_usuarios():
    return respond(ctrl.listar())


@bp.get("/usuarios/<int:usuario_id>")
@self_or_admin_required
def buscar_usuario(usuario_id):
    return respond(ctrl.buscar(usuario_id))


@bp.post("/usuarios")
def criar_usuario():
    return respond(ctrl.criar(request.get_json(silent=True)))


@bp.post("/login")
def login():
    return respond(ctrl.login(request.get_json(silent=True)))
