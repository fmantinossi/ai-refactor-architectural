from flask import Blueprint

from controllers import report_controller as ctrl
from middlewares.auth import admin_required, self_or_admin_required
from routes.helpers import respond

report_bp = Blueprint('reports', __name__)


@report_bp.get('/reports/summary')
@admin_required
def summary_report():
    return respond(ctrl.summary_report())


@report_bp.get('/reports/user/<int:user_id>')
@self_or_admin_required
def user_report(user_id):
    return respond(ctrl.user_report(user_id))
