from flask import Blueprint, g, request

from controllers import task_controller as ctrl
from middlewares.auth import login_required
from routes.helpers import respond

task_bp = Blueprint('tasks', __name__)


@task_bp.get('/tasks')
@login_required
def get_tasks():
    return respond(ctrl.list_tasks())


@task_bp.get('/tasks/search')
@login_required
def search_tasks():
    return respond(ctrl.search_tasks(request.args))


@task_bp.get('/tasks/stats')
@login_required
def task_stats():
    return respond(ctrl.task_stats())


@task_bp.get('/tasks/<int:task_id>')
@login_required
def get_task(task_id):
    return respond(ctrl.get_task(task_id))


@task_bp.post('/tasks')
@login_required
def create_task():
    return respond(ctrl.create_task(request.get_json(silent=True), g.current_user))


@task_bp.put('/tasks/<int:task_id>')
@login_required
def update_task(task_id):
    return respond(ctrl.update_task(task_id, request.get_json(silent=True), g.current_user))


@task_bp.delete('/tasks/<int:task_id>')
@login_required
def delete_task(task_id):
    return respond(ctrl.delete_task(task_id, g.current_user))
