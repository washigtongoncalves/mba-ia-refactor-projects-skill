import logging

from database import db, transaction
from models.category import Category
from models.errors import NotFound
from models.task import Task
from validators.category_validator import parse_category_changes, parse_new_category

logger = logging.getLogger(__name__)


def list_categories():
    """Pares (categoria, quantidade de tasks)."""
    task_counts = Task.count_by(Task.category_id)
    return [(category, task_counts.get(category.id, 0)) for category in Category.list_all()]


def get_category(category_id):
    category = Category.find(category_id)
    if category is None:
        raise NotFound('Categoria não encontrada')
    return category


def create_category(data):
    category = Category(**parse_new_category(data))
    with transaction('Erro ao criar categoria'):
        db.session.add(category)
    logger.info('Categoria criada: %s', category.id)
    return category


def update_category(category, data):
    fields = parse_category_changes(data)
    with transaction('Erro ao atualizar'):
        for name, value in fields.items():
            setattr(category, name, value)
    logger.info('Categoria atualizada: %s', category.id)
    return category


def delete_category(category_id):
    category = get_category(category_id)
    with transaction('Erro ao deletar'):
        db.session.delete(category)
    logger.info('Categoria deletada: %s', category_id)
