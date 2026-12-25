"""Único ponto que lê o ambiente. O resto do código recebe um objeto Settings."""
import logging
import os
import secrets
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

ENV_FILE = Path(__file__).resolve().parent.parent / '.env'
LOCAL = 'local'
PRODUCTION = 'production'
LOOPBACK_HOST = '127.0.0.1'
DEFAULT_PORT = 5000
MAX_PORT = 65535
DEFAULT_DATABASE_URL = 'sqlite:///tasks.db'
TRUE_VALUES = ('1', 'true', 'yes', 'on')


class SettingsError(Exception):
    """Configuração que impede a aplicação de iniciar."""


@dataclass(frozen=True)
class Settings:
    production: bool
    secret_key: str = field(repr=False)
    admin_token: str | None = field(repr=False)
    database_url: str = field(repr=False)
    host: str
    port: int
    debug: bool
    cors_origins: tuple[str, ...]


def load_settings(env=None):
    if env is None:
        load_dotenv(ENV_FILE)
        env = os.environ

    def read(name):
        return env.get(name, '').strip()

    production = _read_mode(read('APP_ENV')) == PRODUCTION
    secret_key, admin_token = read('SECRET_KEY'), read('ADMIN_TOKEN')
    if production:
        _require(SECRET_KEY=secret_key, ADMIN_TOKEN=admin_token)
    elif not secret_key:
        secret_key = secrets.token_hex(32)
        logger.warning('SECRET_KEY não definida: usando uma chave temporária, trocada a cada início')

    debug = read('DEBUG').lower() in TRUE_VALUES
    if production and debug:
        logger.warning('DEBUG ignorado: o modo debug fica sempre desligado em produção')

    return Settings(
        production=production,
        secret_key=secret_key,
        admin_token=admin_token or None,
        database_url=read('DATABASE_URL') or DEFAULT_DATABASE_URL,
        host=(read('HOST') or LOOPBACK_HOST) if production else LOOPBACK_HOST,
        port=_read_port(read('PORT')),
        debug=debug and not production,
        cors_origins=tuple(origin.strip() for origin in read('CORS_ORIGINS').split(',') if origin.strip()),
    )


def _read_mode(value):
    mode = value.lower() or LOCAL
    if mode not in (LOCAL, PRODUCTION):
        # Um erro de digitação não pode deixar a API aberta sem ninguém perceber.
        raise SettingsError(f"APP_ENV inválido: '{value}'. Use '{LOCAL}' ou '{PRODUCTION}'")
    return mode


def _require(**values):
    missing = [name for name, value in values.items() if not value]
    if missing:
        raise SettingsError('Em produção é obrigatório definir: ' + ', '.join(missing))


def _read_port(value):
    if not value:
        return DEFAULT_PORT
    if not value.isdecimal() or not 0 < int(value) <= MAX_PORT:
        raise SettingsError(f"PORT inválida: '{value}'")
    return int(value)
