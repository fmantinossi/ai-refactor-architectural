from flask import Blueprint, request

from src.controllers import produto_controller as ctrl
from src.middlewares.auth import admin_required
from src.views.helpers import respond

bp = Blueprint("produtos", __name__)


@bp.get("/produtos")
def listar_produtos():
    return respond(ctrl.listar())


@bp.get("/produtos/busca")
def buscar_produtos():
    return respond(ctrl.buscar_por_filtro(request.args))


@bp.get("/produtos/<int:produto_id>")
def buscar_produto(produto_id):
    return respond(ctrl.buscar(produto_id))


@bp.post("/produtos")
@admin_required
def criar_produto():
    return respond(ctrl.criar(request.get_json(silent=True)))


@bp.put("/produtos/<int:produto_id>")
@admin_required
def atualizar_produto(produto_id):
    return respond(ctrl.atualizar(produto_id, request.get_json(silent=True)))


@bp.delete("/produtos/<int:produto_id>")
@admin_required
def deletar_produto(produto_id):
    return respond(ctrl.deletar(produto_id))
