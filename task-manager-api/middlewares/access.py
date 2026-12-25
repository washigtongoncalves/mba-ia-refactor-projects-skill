"""Controle de acesso. Cada rota declara seu nível, exigido apenas em produção."""
import hmac
from dataclasses import dataclass
from functools import wraps

from flask import current_app, g, request

from models.errors import NotAuthenticated, PermissionDenied
from models.user import User

EXTENSION_NAME = 'access_control'
FORBIDDEN = 'Acesso negado'


@dataclass(frozen=True)
class Identity:
    user_id: int | None = None
    is_admin: bool = False


ANONYMOUS = Identity()
ADMINISTRATOR = Identity(is_admin=True)


class AccessControl:
    def __init__(self, production, admin_token, tokens):
        self._production = production
        self._admin_token = admin_token
        self.tokens = tokens

    def init_app(self, app):
        app.extensions[EXTENSION_NAME] = self

    def identify(self, authorization):
        """Quem faz a requisição. No modo local a autenticação está desligada."""
        if not self._production:
            return ADMINISTRATOR
        scheme, _, credential = (authorization or '').partition(' ')
        credential = credential.strip()
        if scheme.lower() != 'bearer' or not credential:
            return ANONYMOUS
        if self._is_admin_token(credential):
            return ADMINISTRATOR
        return self._identify_user(credential)

    def _is_admin_token(self, credential):
        # Cabeçalhos HTTP chegam decodificados em latin-1.
        return hmac.compare_digest(credential.encode('latin-1', 'replace'), self._admin_token.encode())

    def _identify_user(self, token):
        claims = self.tokens.read(token)
        if claims is None:
            return ANONYMOUS
        user_id, account_stamp = claims
        user = User.find(user_id)
        if user is None or user.account_stamp != account_stamp or not user.active:
            return ANONYMOUS
        return Identity(user_id=user.id, is_admin=user.is_admin)


def get_access_control():
    return current_app.extensions[EXTENSION_NAME]


def current_identity():
    if 'identity' not in g:
        g.identity = get_access_control().identify(request.headers.get('Authorization'))
    return g.identity


def _require(is_allowed):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            identity = current_identity()
            if identity == ANONYMOUS:
                raise NotAuthenticated('Autenticação necessária')
            if not is_allowed(identity, kwargs):
                raise PermissionDenied(FORBIDDEN)
            return view(*args, **kwargs)
        return wrapper
    return decorator


authenticated = _require(lambda identity, arguments: True)
admin_only = _require(lambda identity, arguments: identity.is_admin)
owner_or_admin = _require(
    lambda identity, arguments: identity.is_admin or identity.user_id == arguments['user_id']
)
