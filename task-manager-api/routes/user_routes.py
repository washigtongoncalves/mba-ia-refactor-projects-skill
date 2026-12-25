from flask import Blueprint, jsonify, request

from controllers import user_controller
from middlewares.access import admin_only, current_identity, owner_or_admin
from utils.clock import utc_now
from views.task_view import render_user_task
from views.user_view import render_user, render_user_with_count, render_user_with_tasks

user_bp = Blueprint('users', __name__)


@user_bp.get('/users')
@admin_only
def list_users():
    return jsonify([render_user_with_count(user, count) for user, count in user_controller.list_users()])


@user_bp.get('/users/<int:user_id>')
@owner_or_admin
def get_user(user_id):
    user = user_controller.get_user(user_id)
    return jsonify(render_user_with_tasks(user, user_controller.list_user_tasks(user_id)))


# Cadastro público. O controller só aceita role diferente de user vindo de um administrador.
@user_bp.post('/users')
def create_user():
    return jsonify(render_user(user_controller.create_user(request.get_json(), current_identity()))), 201


@user_bp.put('/users/<int:user_id>')
@owner_or_admin
def update_user(user_id):
    user = user_controller.get_user(user_id)
    return jsonify(render_user(user_controller.update_user(user, request.get_json(), current_identity())))


@user_bp.delete('/users/<int:user_id>')
@admin_only
def delete_user(user_id):
    user_controller.delete_user(user_id)
    return jsonify({'message': 'Usuário deletado com sucesso'})


@user_bp.get('/users/<int:user_id>/tasks')
@owner_or_admin
def list_user_tasks(user_id):
    now = utc_now()
    return jsonify([render_user_task(task, now) for task in user_controller.list_user_tasks(user_id)])
