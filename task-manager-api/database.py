import logging
from contextlib import contextmanager

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import inspect, text
from sqlalchemy.exc import OperationalError

from models.errors import DomainError, OperationFailed

logger = logging.getLogger(__name__)

SQL_INTEGER_LIMIT = 2 ** 63

db = SQLAlchemy()


class Record(db.Model):
    """Base dos models, com a busca por identificador."""
    __abstract__ = True

    @classmethod
    def find(cls, record_id):
        if record_id is None or not is_storable(record_id):
            return None
        return db.session.get(cls, record_id)


def is_storable(value):
    """Diz se o banco consegue gravar o valor: textos, números, booleanos ou nulo."""
    if isinstance(value, str):
        try:
            value.encode()
        except UnicodeEncodeError:
            return False
        return True
    if isinstance(value, int):
        return -SQL_INTEGER_LIMIT <= value < SQL_INTEGER_LIMIT
    return value is None or isinstance(value, float)


@contextmanager
def transaction(failure_message):
    """Confirma tudo no final ou desfaz tudo, com a mensagem de falha da operação."""
    try:
        yield
        db.session.commit()
    except DomainError:
        db.session.rollback()
        raise
    except Exception as error:
        db.session.rollback()
        raise OperationFailed(failure_message) from error


def init_database(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()
        _add_completed_at()


def _add_completed_at():
    """Leva a coluna completed_at a bancos criados antes dela, sem perder dados."""
    if not _has_completed_at():
        column = db.metadata.tables['tasks'].c.completed_at
        column_type = column.type.compile(db.engine.dialect)
        try:
            with db.engine.begin() as connection:
                connection.execute(text(f'ALTER TABLE tasks ADD COLUMN completed_at {column_type}'))
        except OperationalError:
            # Outro processo pode ter criado a coluna ao iniciar junto com este.
            if not _has_completed_at():
                raise
        else:
            logger.info('Coluna tasks.completed_at adicionada ao banco')
    with db.engine.begin() as connection:
        connection.execute(text(
            "UPDATE tasks SET completed_at = updated_at WHERE status = 'done' AND completed_at IS NULL"
        ))


def _has_completed_at():
    return any(column['name'] == 'completed_at' for column in inspect(db.engine).get_columns('tasks'))
