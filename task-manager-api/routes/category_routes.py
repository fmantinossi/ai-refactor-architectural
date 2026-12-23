from flask import Blueprint, request

from controllers import category_controller as ctrl
from middlewares.auth import admin_required, login_required
from routes.helpers import respond

category_bp = Blueprint('categories', __name__)


@category_bp.get('/categories')
@login_required
def get_categories():
    return respond(ctrl.list_categories())


@category_bp.post('/categories')
@admin_required
def create_category():
    return respond(ctrl.create_category(request.get_json(silent=True)))


@category_bp.put('/categories/<int:cat_id>')
@admin_required
def update_category(cat_id):
    return respond(ctrl.update_category(cat_id, request.get_json(silent=True)))


@category_bp.delete('/categories/<int:cat_id>')
@admin_required
def delete_category(cat_id):
    return respond(ctrl.delete_category(cat_id))
