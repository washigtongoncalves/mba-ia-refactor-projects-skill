"""Regras de entrada de categorias, as mesmas na criação e na atualização."""
from models.category import DEFAULT_COLOR
from validators.common import require_name, require_object, require_storable


def parse_new_category(data):
    data = require_object(data)
    return _parse_fields({'name': None, 'description': '', 'color': DEFAULT_COLOR, **data})


def parse_category_changes(data):
    # Um objeto vazio é aceito e não altera nada.
    return _parse_fields(require_object(data, allow_empty=True))


def _parse_fields(data):
    fields = {}
    if 'name' in data:
        fields['name'] = require_name(data['name'])
    if 'description' in data:
        fields['description'] = require_storable(data['description'], 'Descrição inválida')
    if 'color' in data:
        fields['color'] = require_storable(data['color'], 'Cor inválida')
    return fields
