"""Token de login assinado e com expiração. Carrega só o identificador do usuário."""
from itsdangerous import BadData, URLSafeTimedSerializer

FINALIDADE = "login"


class Tokens:
    def __init__(self, secret_key, validade_segundos):
        self.assinador = URLSafeTimedSerializer(secret_key, salt=FINALIDADE)
        self.validade_segundos = validade_segundos

    def emitir(self, usuario_id):
        return self.assinador.dumps(usuario_id)

    def ler(self, token):
        """Devolve o identificador do usuário, ou None se o token for inválido ou tiver expirado."""
        try:
            return self.assinador.loads(token, max_age=self.validade_segundos)
        except BadData:
            return None
