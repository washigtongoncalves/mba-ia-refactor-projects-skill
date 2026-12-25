from database import is_storable
from models.errors import InvalidInput

INVALID_DATA = 'Dados inválidos'
NAME_REQUIRED = 'Nome é obrigatório'


def require_object(data, allow_empty=False):
    if not isinstance(data, dict) or not (data or allow_empty):
        raise InvalidInput(INVALID_DATA)
    return data


def require_name(value):
    if not value or (isinstance(value, str) and not value.strip()):
        raise InvalidInput(NAME_REQUIRED)
    return require_storable(value, 'Nome inválido')


def require_storable(value, message):
    """Recusa listas, objetos e valores que o banco não consegue gravar."""
    if not is_storable(value):
        raise InvalidInput(message)
    return value


def parse_integer_filter(value, message):
    """Filtro numérico da query string: texto vazio significa sem filtro."""
    if not value:
        return None
    try:
        number = int(value)
    except ValueError:
        raise InvalidInput(message) from None
    return require_storable(number, message)
