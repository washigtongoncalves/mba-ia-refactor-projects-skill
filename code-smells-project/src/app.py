"""Montagem da aplicação: configuração, banco, dependências, middlewares e rotas."""
import logging
from contextlib import closing

from flask import Flask
from flask_cors import CORS

from src.config.configuracao import carregar_configuracao
from src.controllers.administracao_controller import AdministracaoController
from src.controllers.pedido_controller import PedidoController
from src.controllers.produto_controller import ProdutoController
from src.controllers.relatorio_controller import RelatorioController
from src.controllers.sistema_controller import SistemaController
from src.controllers.usuario_controller import UsuarioController
from src.database.carga_inicial import carregar_demonstracao
from src.database.conexao import abrir_conexao, fechar_conexao, obter_conexao
from src.database.esquema import criar_tabelas
from src.database.transacao import transacao
from src.middlewares.acesso import Acesso
from src.middlewares.erros import registrar_erros
from src.middlewares.tokens import Tokens
from src.models.administracao import AdministracaoModel
from src.models.pedido import PedidoModel
from src.models.produto import ProdutoModel
from src.models.relatorio import RelatorioModel
from src.models.sistema import SistemaModel
from src.models.usuario import UsuarioModel
from src.routes import (
    administracao_rotas,
    pedido_rotas,
    produto_rotas,
    relatorio_rotas,
    sistema_rotas,
    usuario_rotas,
)
from src.services.notificacoes import NotificacoesSimuladas

logger = logging.getLogger(__name__)

FORMATO_LOG = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def preparar_banco(configuracao):
    with closing(abrir_conexao(configuracao.caminho_banco)) as conexao, transacao(conexao):
        criar_tabelas(conexao)
        if not configuracao.producao:
            carregar_demonstracao(conexao)


def registrar_rotas(app, configuracao):
    usuarios = UsuarioModel(obter_conexao)
    tokens = Tokens(configuracao.secret_key, configuracao.validade_token_segundos)
    acesso = Acesso(configuracao.producao, configuracao.admin_token, tokens, usuarios)

    app.register_blueprint(sistema_rotas.criar_rotas(
        SistemaController(SistemaModel(obter_conexao)), configuracao.versao, configuracao.ambiente
    ))
    app.register_blueprint(produto_rotas.criar_rotas(ProdutoController(ProdutoModel(obter_conexao)), acesso))
    app.register_blueprint(usuario_rotas.criar_rotas(UsuarioController(usuarios, tokens), acesso))
    app.register_blueprint(pedido_rotas.criar_rotas(
        PedidoController(PedidoModel(obter_conexao), NotificacoesSimuladas()), acesso
    ))
    app.register_blueprint(relatorio_rotas.criar_rotas(RelatorioController(RelatorioModel(obter_conexao)), acesso))
    app.register_blueprint(administracao_rotas.criar_rotas(
        AdministracaoController(AdministracaoModel(obter_conexao)), acesso
    ))


def create_app(configuracao=None):
    configuracao = configuracao or carregar_configuracao()
    logging.basicConfig(level=configuracao.nivel_log, format=FORMATO_LOG)
    logger.info("Iniciando em modo %s", configuracao.ambiente)
    for aviso in configuracao.avisos:
        logger.warning(aviso)

    app = Flask(__name__)
    app.config["CAMINHO_BANCO"] = configuracao.caminho_banco
    if configuracao.origens_cors:
        CORS(app, origins=list(configuracao.origens_cors))
    app.teardown_appcontext(fechar_conexao)

    preparar_banco(configuracao)
    registrar_erros(app)
    registrar_rotas(app, configuracao)
    return app
