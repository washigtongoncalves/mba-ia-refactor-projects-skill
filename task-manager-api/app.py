"""Montagem da aplicação. Importar este módulo não abre banco nem inicia servidor."""
import logging
import sys

from flask import Flask
from flask_cors import CORS

from config.settings import SettingsError, load_settings
from database import init_database
from middlewares.access import AccessControl
from middlewares.error_handler import register_error_handlers
from routes import register_routes
from utils.tokens import TokenSigner

logger = logging.getLogger(__name__)


def create_app(settings=None):
    configure_logging()
    settings = settings or load_settings()

    app = Flask(__name__)
    app.debug = settings.debug
    app.config.from_mapping(
        SECRET_KEY=settings.secret_key,
        SQLALCHEMY_DATABASE_URI=settings.database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        # Os valores gravados, como o hash da senha, não podem ir para o log.
        SQLALCHEMY_ENGINE_OPTIONS={'hide_parameters': True},
    )

    configure_cors(app, settings)
    AccessControl(settings.production, settings.admin_token, TokenSigner(settings.secret_key)).init_app(app)
    init_database(app)
    register_routes(app)
    register_error_handlers(app)
    log_mode(settings)
    return app


def configure_logging():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')


def configure_cors(app, settings):
    if not settings.production:
        CORS(app)
    elif settings.cors_origins:
        CORS(app, origins=list(settings.cors_origins))


def log_mode(settings):
    if settings.production:
        logger.info('Modo production: rotas sensíveis exigem credencial')
    else:
        logger.warning(
            'Modo local: a autenticação está DESLIGADA e nenhuma rota exige credencial. '
            'Defina APP_ENV=production para publicar'
        )


def main():
    configure_logging()
    try:
        settings = load_settings()
    except SettingsError as error:
        sys.exit(f'Configuração inválida: {error}')
    app = create_app(settings)
    app.run(host=settings.host, port=settings.port, debug=settings.debug, load_dotenv=False)


if __name__ == '__main__':
    main()
