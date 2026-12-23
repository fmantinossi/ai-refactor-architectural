from flask import Blueprint, g, request

from controllers import user_controller as ctrl
from middlewares.auth import admin_required, login_required, self_or_admin_required
from routes.helpers import respond

user_bp = Blueprint('users', __name__)


@user_bp.get('/users')
@admin_required
def get_users():
    return respond(ctrl.list_users())


@user_bp.get('/users/<int:user_id>')
@self_or_admin_required
def get_user(user_id):
    return respond(ctrl.get_user(user_id))


@user_bp.post('/users')
def create_user():
    return respond(ctrl.create_user(request.get_json(silent=True)))


@user_bp.put('/users/<int:user_id>')
@login_required
def update_user(user_id):
    return respond(ctrl.update_user(user_id, request.get_json(silent=True), g.current_user))


@user_bp.delete('/users/<int:user_id>')
@admin_required
def delete_user(user_id):
    return respond(ctrl.delete_user(user_id))


@user_bp.get('/users/<int:user_id>/tasks')
@self_or_admin_required
def get_user_tasks(user_id):
    return respond(ctrl.list_user_tasks(user_id))


@user_bp.post('/login')
def login():
    return respond(ctrl.login(request.get_json(silent=True)))
