import logging
from contextlib import contextmanager

from database import db, transaction
from models.errors import Conflict, NotFound, OperationFailed, PermissionDenied
from models.task import Task
from models.user import ROLE_USER, User
from validators.user_validator import EMAIL_TAKEN, parse_new_user, parse_user_changes

logger = logging.getLogger(__name__)

ADMIN_ONLY_FIELDS = ('role', 'active')


def list_users():
    """Pares (usuário, quantidade de tasks)."""
    task_counts = Task.count_by(Task.user_id)
    return [(user, task_counts.get(user.id, 0)) for user in User.list_all()]


def get_user(user_id):
    user = User.find(user_id)
    if user is None:
        raise NotFound('Usuário não encontrado')
    return user


def list_user_tasks(user_id):
    get_user(user_id)
    return Task.list_by_user(user_id)


def create_user(data, identity):
    fields = parse_new_user(data, User.is_email_taken)
    if fields['role'] != ROLE_USER and not identity.is_admin:
        raise PermissionDenied('Apenas administradores podem definir o role')
    user = User()
    user.apply(fields)
    with _saving_user(fields['email'], None, 'Erro ao criar usuário'):
        db.session.add(user)
    logger.info('Usuário criado: %s', user.id)
    return user


def update_user(user, data, identity):
    user_id = user.id
    fields = parse_user_changes(data, lambda email: User.is_email_taken(email, ignoring_id=user_id))
    if not identity.is_admin:
        for name in ADMIN_ONLY_FIELDS:
            if name in fields and fields[name] != getattr(user, name):
                raise PermissionDenied(f'Apenas administradores podem alterar {name}')
    with _saving_user(fields.get('email'), user_id, 'Erro ao atualizar'):
        user.apply(fields)
    logger.info('Usuário atualizado: %s', user_id)
    return user


def delete_user(user_id):
    user = get_user(user_id)
    with transaction('Erro ao deletar'):
        Task.delete_by_user(user_id)
        db.session.delete(user)
    logger.info('Usuário deletado: %s', user_id)


@contextmanager
def _saving_user(email, user_id, failure_message):
    """Grava o usuário. Se outro cadastro simultâneo levou o email, responde como conflito."""
    try:
        with transaction(failure_message):
            yield
    except OperationFailed as failure:
        if email is not None and User.is_email_taken(email, ignoring_id=user_id):
            raise Conflict(EMAIL_TAKEN) from failure
        raise
