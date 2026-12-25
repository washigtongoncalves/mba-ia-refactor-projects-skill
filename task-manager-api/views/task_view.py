"""Campos de task devolvidos em cada resposta. completed_at é interno e não aparece."""


def render_task(task):
    return {
        'id': task.id,
        'title': task.title,
        'description': task.description,
        'status': task.status,
        'priority': task.priority,
        'user_id': task.user_id,
        'category_id': task.category_id,
        'created_at': str(task.created_at),
        'updated_at': str(task.updated_at),
        'due_date': _render_due_date(task),
        'tags': task.tags.split(',') if task.tags else [],
    }


def render_task_detail(task, now):
    return {**render_task(task), 'overdue': task.is_overdue(now)}


def render_task_with_names(task, now):
    return {
        **render_task_detail(task, now),
        'user_name': task.user.name if task.user else None,
        'category_name': task.category.name if task.category else None,
    }


def render_user_task(task, now):
    return {
        'id': task.id,
        'title': task.title,
        'description': task.description,
        'status': task.status,
        'priority': task.priority,
        'created_at': str(task.created_at),
        'due_date': _render_due_date(task),
        'overdue': task.is_overdue(now),
    }


def render_statistics(statistics):
    return {
        'total': statistics['total'],
        **statistics['by_status'],
        'overdue': statistics['overdue'],
        'completion_rate': statistics['completion_rate'],
    }


def _render_due_date(task):
    return str(task.due_date) if task.due_date else None
