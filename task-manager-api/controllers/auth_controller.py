import logging

from database import transaction
from models.errors import NotAuthenticated, OperationFailed, PermissionDenied
from models.user import User
from validators.user_validator import parse_credentials

logger = logging.getLogger(__name__)


def login(data, tokens):
    """Devolve (usuário, token assinado)."""
    email, password = parse_credentials(data)
    user = User.find_by_email(email)
    if user is None or not user.check_password(password):
        raise NotAuthenticated('Credenciais inválidas')
    if not user.active:
        raise PermissionDenied('Usuário inativo')
    if user.has_legacy_password:
        _upgrade_password(user, password)
    return user, tokens.issue(user.id, user.account_stamp)


def _upgrade_password(user, password):
    try:
        with transaction('Erro ao converter a senha'):
            user.set_password(password)
    except OperationFailed:
        # A senha está certa: o login continua, e a conversão é tentada no próximo.
        logger.exception('Falha ao converter o hash da senha do usuário %s', user.id)
