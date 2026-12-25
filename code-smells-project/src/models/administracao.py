import sqlite3
from contextlib import closing

from src.database.transacao import transacao
from src.models.erros import DadosInvalidos
from src.models.validacao import validar_objeto, validar_texto

# dos itens para os cadastros, para não deixar referências soltas
TABELAS_EM_ORDEM_DE_EXCLUSAO = ("itens_pedido", "pedidos", "produtos", "usuarios")

OPERACOES_DE_LEITURA = (
    sqlite3.SQLITE_SELECT,
    sqlite3.SQLITE_READ,
    sqlite3.SQLITE_FUNCTION,
    sqlite3.SQLITE_RECURSIVE,
)
PRAGMAS_DE_LEITURA = ("table_info", "table_xinfo", "table_list", "index_list", "index_info", "foreign_key_list")


def validar_consulta(dados):
    sql = validar_objeto(dados).get("sql")
    if not sql:
        raise DadosInvalidos("Query não informada")
    return validar_texto(sql, "Query inválida")


class AdministracaoModel:
    def __init__(self, obter_conexao):
        self.obter_conexao = obter_conexao

    def apagar_dados(self):
        with transacao(self.obter_conexao()) as conexao:
            for tabela in TABELAS_EM_ORDEM_DE_EXCLUSAO:
                conexao.execute(f"DELETE FROM {tabela}")

    def consultar(self, sql):
        """Executa uma leitura e devolve as linhas, ou None se o comando não começar com SELECT.

        A consulta roda em uma cópia temporária sem as senhas. Filtrar o resultado não bastaria,
        porque uma senha pode ser descoberta por apelidos de coluna, junções e comparações.
        """
        recusadas = []

        def autorizar(operacao, primeiro, _segundo, _banco, _origem):
            if operacao in OPERACOES_DE_LEITURA:
                return sqlite3.SQLITE_OK
            if operacao == sqlite3.SQLITE_PRAGMA and str(primeiro).lower() in PRAGMAS_DE_LEITURA:
                return sqlite3.SQLITE_OK
            recusadas.append(operacao)
            return sqlite3.SQLITE_DENY

        with closing(self._copiar_sem_senhas()) as copia:
            copia.set_authorizer(autorizar)
            try:
                linhas = copia.execute(sql).fetchall()
            except (sqlite3.Error, sqlite3.Warning) as erro:
                mensagem = "Apenas consultas de leitura são permitidas" if recusadas else "Query inválida"
                raise DadosInvalidos(mensagem) from erro
        if not sql.strip().upper().startswith("SELECT"):
            return None
        return [dict(linha) for linha in linhas]

    def _copiar_sem_senhas(self):
        copia = sqlite3.connect(":memory:", isolation_level=None)
        try:
            copia.row_factory = sqlite3.Row
            self.obter_conexao().backup(copia)
            copia.execute("PRAGMA secure_delete = ON")
            copia.execute("UPDATE usuarios SET senha = ''")
            copia.execute("VACUUM")  # descarta as páginas livres, que podem ter conteúdo antigo
            copia.execute("PRAGMA query_only = ON")
        except BaseException:
            copia.close()
            raise
        return copia
