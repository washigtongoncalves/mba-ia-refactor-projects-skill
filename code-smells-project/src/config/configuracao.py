"""Configuração da aplicação. Único lugar que lê variáveis de ambiente."""
import logging
import os
import secrets
from dataclasses import dataclass, field

VERSAO = "1.0.0"

MODO_LOCAL = "local"
MODO_PRODUCAO = "production"
MODOS_ACEITOS = (MODO_LOCAL, MODO_PRODUCAO)

HOST_LOCAL = "127.0.0.1"
PORTA_PADRAO = 5000
BANCO_PADRAO = "loja.db"
VALIDADE_TOKEN_PADRAO_HORAS = 8
SEGUNDOS_POR_HORA = 3600
VALORES_VERDADEIROS = ("1", "true", "sim", "yes", "on")


class ConfiguracaoInvalida(RuntimeError):
    """Impede a inicialização e diz qual variável precisa ser corrigida."""


@dataclass(frozen=True)
class Configuracao:
    producao: bool
    # repr=False evita que os segredos apareçam em logs e tracebacks
    secret_key: str = field(repr=False)
    admin_token: str = field(repr=False)
    host: str
    porta: int
    debug: bool
    caminho_banco: str
    origens_cors: tuple
    validade_token_segundos: int
    nivel_log: int
    versao: str = VERSAO
    avisos: tuple = ()

    @property
    def ambiente(self):
        return "producao" if self.producao else "local"


def _ler_inteiro_positivo(ambiente, nome, padrao):
    texto = ambiente.get(nome, "").strip()
    if not texto:
        return padrao
    if not (texto.isascii() and texto.isdigit()) or int(texto) == 0:
        raise ConfiguracaoInvalida(f"{nome} deve ser um número inteiro maior que zero")
    return int(texto)


def _ler_nivel_log(ambiente):
    nome = ambiente.get("LOG_LEVEL", "").strip().upper() or "INFO"
    nivel = logging.getLevelName(nome)
    if not isinstance(nivel, int):
        raise ConfiguracaoInvalida("LOG_LEVEL deve ser DEBUG, INFO, WARNING, ERROR ou CRITICAL")
    return nivel


def carregar_configuracao(ambiente=None):
    ambiente = os.environ if ambiente is None else ambiente
    avisos = []

    modo = ambiente.get("APP_ENV", "").strip().lower() or MODO_LOCAL
    producao = modo == MODO_PRODUCAO
    if modo not in MODOS_ACEITOS:
        avisos.append(
            f"APP_ENV não reconhecido, usando o modo local. Valores aceitos: {', '.join(MODOS_ACEITOS)}"
        )

    secret_key = ambiente.get("SECRET_KEY", "").strip()
    if not secret_key:
        if producao:
            raise ConfiguracaoInvalida("SECRET_KEY é obrigatória em produção")
        secret_key = secrets.token_hex(32)
        avisos.append("SECRET_KEY não definida: usando uma chave temporária, os tokens expiram ao reiniciar")

    admin_token = ambiente.get("ADMIN_TOKEN", "").strip()
    if producao and not admin_token:
        avisos.append("ADMIN_TOKEN não definido: /admin/query e /admin/reset-db sempre responderão 403")
    if not producao:
        avisos.append("Modo local: as rotas sensíveis respondem sem credencial. Use APP_ENV=production para protegê-las")

    origens = tuple(o.strip() for o in ambiente.get("CORS_ORIGINS", "").split(",") if o.strip())

    return Configuracao(
        producao=producao,
        secret_key=secret_key,
        admin_token=admin_token,
        host=(ambiente.get("HOST", "").strip() or HOST_LOCAL) if producao else HOST_LOCAL,
        porta=_ler_inteiro_positivo(ambiente, "PORT", PORTA_PADRAO),
        debug=not producao and ambiente.get("DEBUG", "").strip().lower() in VALORES_VERDADEIROS,
        caminho_banco=ambiente.get("DATABASE_PATH", "").strip() or BANCO_PADRAO,
        origens_cors=origens if producao else ("*",),
        validade_token_segundos=SEGUNDOS_POR_HORA
        * _ler_inteiro_positivo(ambiente, "TOKEN_VALIDADE_HORAS", VALIDADE_TOKEN_PADRAO_HORAS),
        nivel_log=_ler_nivel_log(ambiente),
        avisos=tuple(avisos),
    )
