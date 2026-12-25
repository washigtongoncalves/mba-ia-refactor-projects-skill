import sqlite3

from src.models.erros import BancoIndisponivel


class SistemaModel:
    def __init__(self, obter_conexao):
        self.obter_conexao = obter_conexao

    def contar_registros(self):
        try:
            linha = self.obter_conexao().execute(
                "SELECT (SELECT COUNT(*) FROM produtos WHERE ativo = 1) AS produtos,"
                " (SELECT COUNT(*) FROM usuarios) AS usuarios,"
                " (SELECT COUNT(*) FROM pedidos) AS pedidos"
            ).fetchone()
        except sqlite3.Error as erro:
            raise BancoIndisponivel("Falha ao consultar o banco") from erro
        return dict(linha)
