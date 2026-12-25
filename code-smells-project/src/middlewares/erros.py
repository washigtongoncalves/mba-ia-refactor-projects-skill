"""Tradução central de erros para respostas HTTP. O detalhe fica só no log."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from src.middlewares.acesso import AcessoNegado, NaoAutenticado
from src.models.erros import (
    BancoIndisponivel,
    CredenciaisInvalidas,
    DadosInvalidos,
    NaoEncontrado,
    PedidoRecusado,
)

logger = logging.getLogger(__name__)

MENSAGEM_ERRO_INTERNO = "Erro interno do servidor"


def registrar_erros(app):
    @app.errorhandler(DadosInvalidos)
    def dados_invalidos(erro):
        return jsonify({"erro": erro.mensagem}), 400

    @app.errorhandler(NaoEncontrado)
    def nao_encontrado(erro):
        return jsonify({"erro": erro.mensagem}), 404

    @app.errorhandler(PedidoRecusado)
    def pedido_recusado(erro):
        return jsonify({"erro": erro.mensagem, "sucesso": False}), 400

    @app.errorhandler(CredenciaisInvalidas)
    def credenciais_invalidas(erro):
        return jsonify({"erro": erro.mensagem, "sucesso": False}), 401

    @app.errorhandler(NaoAutenticado)
    def nao_autenticado(_erro):
        return jsonify({"erro": "Autenticação necessária"}), 401, {"WWW-Authenticate": "Bearer"}

    @app.errorhandler(AcessoNegado)
    def acesso_negado(_erro):
        return jsonify({"erro": "Acesso negado"}), 403

    @app.errorhandler(BancoIndisponivel)
    def banco_indisponivel(erro):
        logger.error("Banco indisponível", exc_info=erro)
        return jsonify({"status": "erro", "detalhes": MENSAGEM_ERRO_INTERNO}), 500

    @app.errorhandler(Exception)
    def inesperado(erro):
        if isinstance(erro, HTTPException):
            return erro
        logger.error("Erro não tratado", exc_info=erro)
        return jsonify({"erro": MENSAGEM_ERRO_INTERNO}), 500
