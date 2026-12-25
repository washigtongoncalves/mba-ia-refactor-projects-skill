"""Falhas do domínio. A tradução para HTTP fica em middlewares/error_handler.py."""


class DomainError(Exception):
    def __init__(self, message):
        super().__init__(message)
        self.message = message


class InvalidInput(DomainError):
    pass


class NotFound(DomainError):
    pass


class Conflict(DomainError):
    pass


class NotAuthenticated(DomainError):
    pass


class PermissionDenied(DomainError):
    pass


class OperationFailed(DomainError):
    """Falha interna. A causa vai para o log, não para o cliente."""
