from flask import Blueprint, jsonify

from controllers import report_controller
from middlewares.access import authenticated, owner_or_admin
from views.report_view import render_summary, render_user_report

report_bp = Blueprint('reports', __name__)


@report_bp.get('/reports/summary')
@authenticated
def get_summary():
    return jsonify(render_summary(report_controller.get_summary()))


@report_bp.get('/reports/user/<int:user_id>')
@owner_or_admin
def get_user_report(user_id):
    return jsonify(render_user_report(*report_controller.get_user_report(user_id)))
