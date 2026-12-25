"""Conexão SQLite: uma por requisição, fechada ao final."""
import sqlite3

from flask import current_app, g

ESPERA_POR_BLOQUEIO_SEGUNDOS = 10


def abrir_conexao(caminho):
    # isolation_level=None: cada comando é confirmado sozinho, exceto dentro de transacao()
    conexao = sqlite3.connect(caminho, timeout=ESPERA_POR_BLOQUEIO_SEGUNDOS, isolation_level=None)
    conexao.row_factory = sqlite3.Row
    # apaga do arquivo o conteúdo substituído, como as senhas antigas convertidas para hash
    conexao.execute("PRAGMA secure_delete = ON")
    return conexao


def obter_conexao():
    if "conexao" not in g:
        g.conexao = abrir_conexao(current_app.config["CAMINHO_BANCO"])
    return g.conexao


def fechar_conexao(_erro=None):
    conexao = g.pop("conexao", None)
    if conexao is not None:
        conexao.close()
