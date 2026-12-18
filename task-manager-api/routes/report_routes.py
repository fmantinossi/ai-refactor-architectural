from flask import Blueprint

from controllers import report_controller as ctrl
from routes.helpers import respond

report_bp = Blueprint('reports', __name__)


@report_bp.get('/reports/summary')
def summary_report():
    return respond(ctrl.summary_report())


@report_bp.get('/reports/user/<int:user_id>')
def user_report(user_id):
    return respond(ctrl.user_report(user_id))
