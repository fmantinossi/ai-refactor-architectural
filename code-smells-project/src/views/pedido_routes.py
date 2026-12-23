from flask import Blueprint, g, request

from src.controllers import pedido_controller as ctrl
from src.middlewares.auth import admin_required, login_required, self_or_admin_required
from src.views.helpers import respond

bp = Blueprint("pedidos", __name__)


@bp.post("/pedidos")
@login_required
def criar_pedido():
    return respond(ctrl.criar(request.get_json(silent=True), g.usuario))


@bp.get("/pedidos")
@admin_required
def listar_todos_pedidos():
    return respond(ctrl.listar_todos())


@bp.get("/pedidos/usuario/<int:usuario_id>")
@self_or_admin_required
def listar_pedidos_usuario(usuario_id):
    return respond(ctrl.listar_por_usuario(usuario_id))


@bp.put("/pedidos/<int:pedido_id>/status")
@admin_required
def atualizar_status_pedido(pedido_id):
    return respond(ctrl.atualizar_status(pedido_id, request.get_json(silent=True)))
