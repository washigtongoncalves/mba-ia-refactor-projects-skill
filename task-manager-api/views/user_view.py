"""Campos públicos de usuário. O hash da senha nunca entra aqui."""
from views.task_view import render_task


def render_user(user):
    return {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'role': user.role,
        'active': user.active,
        'created_at': str(user.created_at),
    }


def render_user_with_count(user, task_count):
    return {**render_user(user), 'task_count': task_count}


def render_user_with_tasks(user, tasks):
    return {**render_user(user), 'tasks': [render_task(task) for task in tasks]}
