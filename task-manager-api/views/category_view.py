def render_category(category):
    return {
        'id': category.id,
        'name': category.name,
        'description': category.description,
        'color': category.color,
        'created_at': str(category.created_at),
    }


def render_category_with_count(category, task_count):
    return {**render_category(category), 'task_count': task_count}
