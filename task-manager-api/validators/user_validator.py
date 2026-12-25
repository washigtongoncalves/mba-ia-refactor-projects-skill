"""Regras de entrada de usuários e do login."""
from models.errors import Conflict, InvalidInput
from models.user import EMAIL_PATTERN, MIN_PASSWORD_LENGTH, ROLE_USER, ROLES
from validators.common import INVALID_DATA, require_name, require_object, require_storable

EMAIL_TAKEN = 'Email já cadastrado'


def parse_new_user(data, is_email_taken):
    data = require_object(data)
    name = require_name(data.get('name'))
    email, password = data.get('email'), data.get('password')
    if not email:
        raise InvalidInput('Email é obrigatório')
    if not password:
        raise InvalidInput('Senha é obrigatória')
    _check_email(email)
    _check_password(password, f'Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres')
    if is_email_taken(email):
        raise Conflict(EMAIL_TAKEN)
    return {
        'name': name,
        'email': email,
        'password': password,
        'role': _parse_role(data.get('role', ROLE_USER)),
    }


def parse_user_changes(data, is_email_taken):
    data = require_object(data)
    fields = {}
    if 'name' in data:
        fields['name'] = require_name(data['name'])
    if 'email' in data:
        _check_email(data['email'])
        if is_email_taken(data['email']):
            raise Conflict(EMAIL_TAKEN)
        fields['email'] = data['email']
    if 'password' in data:
        _check_password(data['password'], 'Senha muito curta')
        fields['password'] = data['password']
    if 'role' in data:
        fields['role'] = _parse_role(data['role'])
    if 'active' in data:
        fields['active'] = _parse_active(data['active'])
    return fields


def parse_credentials(data):
    data = require_object(data)
    email, password = data.get('email'), data.get('password')
    if not email or not password:
        raise InvalidInput('Email e senha são obrigatórios')
    require_storable(email, INVALID_DATA)
    if not isinstance(password, str):
        raise InvalidInput(INVALID_DATA)
    return email, require_storable(password, INVALID_DATA)


def _check_email(value):
    if not isinstance(value, str) or not EMAIL_PATTERN.match(value):
        raise InvalidInput('Email inválido')


def _check_password(value, too_short_message):
    if not isinstance(value, str):
        raise InvalidInput('Senha inválida')
    if len(value) < MIN_PASSWORD_LENGTH:
        raise InvalidInput(too_short_message)
    require_storable(value, 'Senha inválida')


def _parse_role(value):
    if value not in ROLES:
        raise InvalidInput('Role inválido')
    return value


def _parse_active(value):
    if value not in (True, False, None):
        raise InvalidInput('Valor de active inválido')
    return value if value is None else bool(value)
