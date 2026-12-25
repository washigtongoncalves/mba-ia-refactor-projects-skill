"""Ponto de entrada: `python app.py`. A montagem fica em src/app.py."""
import sys

from src.app import create_app
from src.config.configuracao import ConfiguracaoInvalida, carregar_configuracao


def main():
    try:
        configuracao = carregar_configuracao()
    except ConfiguracaoInvalida as erro:
        sys.exit(f"Configuração inválida: {erro}")
    app = create_app(configuracao)
    app.run(host=configuracao.host, port=configuracao.porta, debug=configuracao.debug)


if __name__ == "__main__":
    main()
