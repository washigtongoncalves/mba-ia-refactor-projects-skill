"""Conversões e verificações de tipo usadas por mais de um domínio."""
import math
import re

from src.models.erros import DadosInvalidos

MENSAGEM_DADOS_INVALIDOS = "Dados inválidos"
MAIOR_INTEIRO_SQLITE = 2**63 - 1
IDENTIFICADOR_EM_TEXTO = re.compile(r"\s*-?\d{1,100}\s*", re.ASCII)


def validar_objeto(dados):
    if not isinstance(dados, dict):
        raise DadosInvalidos(MENSAGEM_DADOS_INVALIDOS)
    return dados


def validar_numero(valor, mensagem):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise DadosInvalidos(mensagem)
    try:
        finito = math.isfinite(valor)
    except OverflowError:
        finito = False
    if not finito:
        raise DadosInvalidos(mensagem)
    return valor


def validar_inteiro(valor, mensagem):
    """Aceita também números como 2.0, que o JSON não distingue de 2."""
    numero = validar_numero(valor, mensagem)
    if numero != int(numero):
        raise DadosInvalidos(mensagem)
    return int(numero)


def validar_identificador(valor, mensagem):
    """Aceita também o identificador enviado como texto, como "2"."""
    if isinstance(valor, str) and IDENTIFICADOR_EM_TEXTO.fullmatch(valor):
        return int(valor)
    return validar_inteiro(valor, mensagem)


def validar_texto(valor, mensagem):
    if not isinstance(valor, str):
        raise DadosInvalidos(mensagem)
    try:
        valor.encode("utf-8")
    except UnicodeEncodeError as erro:
        raise DadosInvalidos(mensagem) from erro
    return valor


def inteiro_para_sql(valor):
    """O SQLite guarda inteiros de até 64 bits. Acima disso, ele mesmo usa ponto flutuante."""
    return valor if abs(valor) <= MAIOR_INTEIRO_SQLITE else float(valor)
