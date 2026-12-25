PRIORITY_LABELS = {1: 'critical', 2: 'high', 3: 'medium', 4: 'low', 5: 'minimal'}


def render_summary(summary):
    return {
        'generated_at': str(summary['generated_at']),
        'overview': {
            'total_tasks': summary['total_tasks'],
            'total_users': summary['total_users'],
            'total_categories': summary['total_categories'],
        },
        'tasks_by_status': summary['by_status'],
        'tasks_by_priority': {
            PRIORITY_LABELS[level]: count for level, count in summary['by_priority'].items()
        },
        'overdue': {
            'count': len(summary['overdue']),
            'tasks': [_render_overdue(**item) for item in summary['overdue']],
        },
        'recent_activity': {
            'tasks_created_last_7_days': summary['recently_created'],
            'tasks_completed_last_7_days': summary['recently_completed'],
        },
        'user_productivity': [_render_productivity(**item) for item in summary['productivity']],
    }


def render_user_report(user, statistics):
    return {
        'user': {'id': user.id, 'name': user.name, 'email': user.email},
        'statistics': {
            'total_tasks': statistics['total'],
            **statistics['by_status'],
            'overdue': statistics['overdue'],
            'high_priority': statistics['high_priority'],
            'completion_rate': statistics['completion_rate'],
        },
    }


def _render_overdue(task, days_overdue):
    return {
        'id': task.id,
        'title': task.title,
        'due_date': str(task.due_date),
        'days_overdue': days_overdue,
    }


def _render_productivity(user, total, completed, completion_rate):
    return {
        'user_id': user.id,
        'user_name': user.name,
        'total_tasks': total,
        'completed_tasks': completed,
        'completion_rate': completion_rate,
    }
