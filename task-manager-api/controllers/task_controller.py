import logging

from database import db, transaction
from models import report
from models.category import Category
from models.errors import NotFound
from models.task import Task
from models.user import User
from utils.clock import utc_now
from validators.task_validator import parse_new_task, parse_search, parse_task_changes

logger = logging.getLogger(__name__)


def list_tasks():
    return Task.list_with_names()


def get_task(task_id):
    task = Task.find(task_id)
    if task is None:
        raise NotFound('Task não encontrada')
    return task


def create_task(data):
    task = Task()
    task.apply(parse_new_task(data, User.find, Category.find), utc_now())
    with transaction('Erro ao criar task'):
        db.session.add(task)
    logger.info('Task criada: %s', task.id)
    return task


def update_task(task, data):
    fields = parse_task_changes(data, User.find, Category.find)
    now = utc_now()
    with transaction('Erro ao atualizar'):
        task.apply(fields, now)
        task.updated_at = now
    logger.info('Task atualizada: %s', task.id)
    return task


def delete_task(task_id):
    task = get_task(task_id)
    with transaction('Erro ao deletar'):
        db.session.delete(task)
    logger.info('Task deletada: %s', task_id)


def search_tasks(args):
    return Task.search(**parse_search(args))


def get_statistics():
    return report.task_statistics(utc_now())
