"""Transação explícita sobre uma conexão recebida."""
from contextlib import contextmanager


@contextmanager
def transacao(conexao):
    """Confirma tudo ao final ou desfaz tudo em caso de erro."""
    conexao.execute("BEGIN IMMEDIATE")
    try:
        yield conexao
        conexao.commit()
    except BaseException:
        conexao.rollback()
        raise
