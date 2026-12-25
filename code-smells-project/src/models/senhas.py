"""Hash de senhas, com suporte às senhas antigas gravadas em texto puro."""
import hmac
import re

from werkzeug.security import check_password_hash, generate_password_hash

FORMATO_HASH = re.compile(r"scrypt:\d+:\d+:\d+\$[^$]+\$[0-9a-f]{128}")


def gerar_hash(senha):
    return generate_password_hash(senha, method="scrypt")


def esta_em_texto_puro(senha_gravada):
    return FORMATO_HASH.fullmatch(senha_gravada) is None


def conferir_senha(senha_gravada, senha_informada):
    if esta_em_texto_puro(senha_gravada):
        return hmac.compare_digest(senha_gravada.encode(), senha_informada.encode())
    return check_password_hash(senha_gravada, senha_informada)
