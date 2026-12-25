import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from models.errors import (
    Conflict,
    DomainError,
    InvalidInput,
    NotAuthenticated,
    NotFound,
    OperationFailed,
    PermissionDenied,
)

logger = logging.getLogger(__name__)

STATUS_BY_ERROR = {
    InvalidInput: 400,
    NotAuthenticated: 401,
    PermissionDenied: 403,
    NotFound: 404,
    Conflict: 409,
    OperationFailed: 500,
}


def register_error_handlers(app):
    app.register_error_handler(DomainError, _handle_domain_error)
    app.register_error_handler(Exception, _handle_unexpected_error)


def _handle_domain_error(error):
    if isinstance(error, OperationFailed):
        logger.error('%s', error.message, exc_info=error)
    return jsonify({'error': error.message}), STATUS_BY_ERROR[type(error)]


def _handle_unexpected_error(error):
    if isinstance(error, HTTPException):
        # Rota inexistente, método não permitido e JSON malformado seguem a resposta do Flask.
        return error
    logger.exception('Erro não tratado')
    return jsonify({'error': 'Erro interno'}), 500
