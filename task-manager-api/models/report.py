"""Indicadores calculados sobre as tasks."""
from datetime import timedelta

from models.category import Category
from models.task import (
    HIGH_PRIORITY_LIMIT,
    MAX_PRIORITY,
    MIN_PRIORITY,
    STATUS_DONE,
    STATUSES,
    Task,
)
from models.user import User

RECENT_ACTIVITY_DAYS = 7


def calculate_percentage(part, total):
    if total == 0:
        return 0
    return round((part / total) * 100, 2)


def task_statistics(now):
    total, by_status = _count_by_status()
    return {
        'total': total,
        'by_status': by_status,
        'overdue': Task.count_where(Task.overdue_condition(now)),
        'completion_rate': calculate_percentage(by_status[STATUS_DONE], total),
    }


def summary(now):
    total_tasks, by_status = _count_by_status()
    by_priority = Task.count_by(Task.priority)
    users = User.list_all()
    recent_start = now - timedelta(days=RECENT_ACTIVITY_DAYS)
    return {
        'generated_at': now,
        'total_tasks': total_tasks,
        'total_users': len(users),
        'total_categories': Category.count(),
        'by_status': by_status,
        'by_priority': {level: by_priority.get(level, 0) for level in range(MIN_PRIORITY, MAX_PRIORITY + 1)},
        'overdue': [
            {'task': task, 'days_overdue': (now - task.due_date).days} for task in Task.list_overdue(now)
        ],
        'recently_created': Task.count_where(Task.created_at >= recent_start),
        'recently_completed': Task.count_where(
            Task.status == STATUS_DONE, Task.completed_at >= recent_start
        ),
        'productivity': _productivity(users),
    }


def user_statistics(user_id, now):
    tasks = Task.list_by_user(user_id)
    by_status = {status: sum(task.status == status for task in tasks) for status in STATUSES}
    return {
        'total': len(tasks),
        'by_status': by_status,
        'overdue': sum(task.is_overdue(now) for task in tasks),
        'high_priority': sum(
            task.priority is not None and task.priority <= HIGH_PRIORITY_LIMIT for task in tasks
        ),
        'completion_rate': calculate_percentage(by_status[STATUS_DONE], len(tasks)),
    }


def _count_by_status():
    counts = Task.count_by(Task.status)
    return sum(counts.values()), {status: counts.get(status, 0) for status in STATUSES}


def _productivity(users):
    totals = Task.count_by(Task.user_id)
    completed = Task.count_by(Task.user_id, Task.status == STATUS_DONE)
    return [
        {
            'user': user,
            'total': totals.get(user.id, 0),
            'completed': completed.get(user.id, 0),
            'completion_rate': calculate_percentage(completed.get(user.id, 0), totals.get(user.id, 0)),
        }
        for user in users
    ]
