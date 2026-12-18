from flask import Blueprint, request

from src.controllers import pedido_controller as ctrl
from src.views.helpers import respond

bp = Blueprint("pedidos", __name__)


@bp.post("/pedidos")
def criar_pedido():
    return respond(ctrl.criar(request.get_json(silent=True)))


@bp.get("/pedidos")
def listar_todos_pedidos():
    return respond(ctrl.listar_todos())


@bp.get("/pedidos/usuario/<int:usuario_id>")
def listar_pedidos_usuario(usuario_id):
    return respond(ctrl.listar_por_usuario(usuario_id))


@bp.put("/pedidos/<int:pedido_id>/status")
def atualizar_status_pedido(pedido_id):
    return respond(ctrl.atualizar_status(pedido_id, request.get_json(silent=True)))
