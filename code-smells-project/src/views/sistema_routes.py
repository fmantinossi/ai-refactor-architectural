from flask import Blueprint

from src.controllers import sistema_controller as ctrl
from src.middlewares.auth import admin_required, require_admin
from src.views.helpers import respond

bp = Blueprint("sistema", __name__)


@bp.get("/")
def index():
    return respond(ctrl.index())


@bp.get("/health")
def health_check():
    return respond(ctrl.health())


@bp.get("/relatorios/vendas")
@admin_required
def relatorio_vendas():
    return respond(ctrl.relatorio_vendas())


@bp.post("/admin/reset-db")
@require_admin
def reset_database():
    return respond(ctrl.reset_database())
