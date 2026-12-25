"""Regras de entrada de tasks, as mesmas na criação e na atualização."""
from datetime import datetime

from models.errors import InvalidInput, NotFound
from models.task import (
    DEFAULT_PRIORITY,
    MAX_PRIORITY,
    MAX_TITLE_LENGTH,
    MIN_PRIORITY,
    MIN_TITLE_LENGTH,
    STATUS_PENDING,
    STATUSES,
)
from validators.common import parse_integer_filter, require_object, require_storable

DATE_FORMAT = '%Y-%m-%d'
TITLE_REQUIRED = 'Título é obrigatório'
INVALID_USER = 'Usuário inválido'
INVALID_PRIORITY = 'Prioridade inválida'


def parse_new_task(data, find_user, find_category):
    data = require_object(data)
    if not data.get('title'):
        raise InvalidInput(TITLE_REQUIRED)
    complete = {
        'description': '',
        'status': STATUS_PENDING,
        'priority': DEFAULT_PRIORITY,
        **data,
        # Na criação, tags vazias são gravadas como ausentes.
        'tags': data.get('tags') or None,
    }
    return _parse_fields(
        complete, find_user, find_category, 'Formato de data inválido. Use YYYY-MM-DD'
    )


def parse_task_changes(data, find_user, find_category):
    return _parse_fields(require_object(data), find_user, find_category, 'Formato de data inválido')


def parse_search(args):
    return {
        'term': args.get('q', ''),
        'status': args.get('status', ''),
        'priority': parse_integer_filter(args.get('priority', ''), INVALID_PRIORITY),
        'user_id': parse_integer_filter(args.get('user_id', ''), INVALID_USER),
    }


def _parse_fields(data, find_user, find_category, invalid_date_message):
    # A ordem define qual erro o cliente recebe quando há mais de um.
    parsers = (
        ('title', _parse_title),
        ('status', _parse_status),
        ('priority', _parse_priority),
        ('user_id', lambda value: _parse_reference(
            value, find_user, INVALID_USER, 'Usuário não encontrado')),
        ('category_id', lambda value: _parse_reference(
            value, find_category, 'Categoria inválida', 'Categoria não encontrada')),
        ('due_date', lambda value: _parse_due_date(value, invalid_date_message)),
        ('tags', _parse_tags),
        ('description', lambda value: require_storable(value, 'Descrição inválida')),
    )
    return {name: parse(data[name]) for name, parse in parsers if name in data}


def _parse_title(value):
    if value is None:
        raise InvalidInput(TITLE_REQUIRED)
    if not isinstance(value, str):
        raise InvalidInput('Título inválido')
    if len(value) < MIN_TITLE_LENGTH:
        raise InvalidInput('Título muito curto')
    if len(value) > MAX_TITLE_LENGTH:
        raise InvalidInput('Título muito longo')
    if not value.strip():
        raise InvalidInput(TITLE_REQUIRED)
    return require_storable(value, 'Título inválido')


def _parse_status(value):
    if value not in STATUSES:
        raise InvalidInput('Status inválido')
    return value


def _parse_priority(value):
    if not isinstance(value, (int, float)):
        raise InvalidInput(INVALID_PRIORITY)
    if not MIN_PRIORITY <= value <= MAX_PRIORITY:
        raise InvalidInput(f'Prioridade deve ser entre {MIN_PRIORITY} e {MAX_PRIORITY}')
    if value != int(value):
        raise InvalidInput(INVALID_PRIORITY)
    return int(value)


def _parse_reference(value, find, invalid_message, missing_message):
    if value is None:
        return None
    if isinstance(value, (list, dict)):
        raise InvalidInput(invalid_message)
    record = find(value)
    if record is None:
        raise NotFound(missing_message)
    return record.id


def _parse_due_date(value, invalid_message):
    if not value:
        return None
    try:
        return datetime.strptime(value, DATE_FORMAT)
    except (TypeError, ValueError):
        raise InvalidInput(invalid_message) from None


def _parse_tags(value):
    message = 'Tags inválidas'
    if isinstance(value, list):
        if not all(isinstance(tag, str) for tag in value):
            raise InvalidInput(message)
        value = ','.join(value)
    return require_storable(value, message)
