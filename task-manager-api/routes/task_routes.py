from flask import Blueprint, jsonify, request

from controllers import task_controller
from middlewares.access import authenticated
from utils.clock import utc_now
from views.task_view import (
    render_statistics,
    render_task,
    render_task_detail,
    render_task_with_names,
)

task_bp = Blueprint('tasks', __name__)


@task_bp.get('/tasks')
@authenticated
def list_tasks():
    now = utc_now()
    return jsonify([render_task_with_names(task, now) for task in task_controller.list_tasks()])


@task_bp.get('/tasks/<int:task_id>')
@authenticated
def get_task(task_id):
    return jsonify(render_task_detail(task_controller.get_task(task_id), utc_now()))


@task_bp.post('/tasks')
@authenticated
def create_task():
    return jsonify(render_task(task_controller.create_task(request.get_json()))), 201


@task_bp.put('/tasks/<int:task_id>')
@authenticated
def update_task(task_id):
    task = task_controller.get_task(task_id)
    return jsonify(render_task(task_controller.update_task(task, request.get_json())))


@task_bp.delete('/tasks/<int:task_id>')
@authenticated
def delete_task(task_id):
    task_controller.delete_task(task_id)
    return jsonify({'message': 'Task deletada com sucesso'})


@task_bp.get('/tasks/search')
@authenticated
def search_tasks():
    return jsonify([render_task(task) for task in task_controller.search_tasks(request.args)])


@task_bp.get('/tasks/stats')
@authenticated
def get_statistics():
    return jsonify(render_statistics(task_controller.get_statistics()))
