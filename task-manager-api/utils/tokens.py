from itsdangerous import BadData, URLSafeTimedSerializer

TOKEN_SALT = 'task-manager-api.login'
TOKEN_MAX_AGE_SECONDS = 24 * 60 * 60


class TokenSigner:
    """Emite e confere os tokens de login, assinados e com expiração."""

    def __init__(self, secret_key, max_age=TOKEN_MAX_AGE_SECONDS):
        self._serializer = URLSafeTimedSerializer(secret_key, salt=TOKEN_SALT)
        self._max_age = max_age

    def issue(self, user_id, account_stamp):
        return self._serializer.dumps({'id': user_id, 'account': account_stamp})

    def read(self, token):
        """Devolve (id, carimbo da conta) ou None se o token for inválido ou expirado."""
        try:
            payload = self._serializer.loads(token, max_age=self._max_age)
        except BadData:
            return None
        return payload['id'], payload['account']
