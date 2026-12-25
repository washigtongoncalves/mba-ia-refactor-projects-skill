from src.models.erros import DadosInvalidos
from src.models.validacao import (
    MENSAGEM_DADOS_INVALIDOS,
    inteiro_para_sql,
    validar_inteiro,
    validar_numero,
    validar_texto,
)

NOME_TAMANHO_MINIMO = 2
NOME_TAMANHO_MAXIMO = 200
CATEGORIA_PADRAO = "geral"
CATEGORIAS_VALIDAS = ("informatica", "moveis", "vestuario", CATEGORIA_PADRAO, "eletronicos", "livros")
CAMPOS_OBRIGATORIOS = (
    ("nome", "Nome é obrigatório"),
    ("preco", "Preço é obrigatório"),
    ("estoque", "Estoque é obrigatório"),
)

SELECAO = "SELECT id, nome, descricao, preco, estoque, categoria, ativo, criado_em FROM produtos WHERE ativo = 1"


def validar_produto(dados):
    """Regras únicas para criar e atualizar."""
    if not dados:
        raise DadosInvalidos(MENSAGEM_DADOS_INVALIDOS)
    campos = dados if isinstance(dados, dict) else {}
    for campo, mensagem in CAMPOS_OBRIGATORIOS:
        if campo not in campos:
            raise DadosInvalidos(mensagem)

    preco = validar_numero(campos["preco"], "Preço inválido")
    if preco < 0:
        raise DadosInvalidos("Preço não pode ser negativo")
    estoque = validar_inteiro(campos["estoque"], "Estoque inválido")
    if estoque < 0:
        raise DadosInvalidos("Estoque não pode ser negativo")

    nome = validar_texto(campos["nome"], "Nome inválido")
    if len(nome) < NOME_TAMANHO_MINIMO:
        raise DadosInvalidos("Nome muito curto")
    if len(nome) > NOME_TAMANHO_MAXIMO:
        raise DadosInvalidos("Nome muito longo")
    if not nome.strip():
        raise DadosInvalidos("Nome é obrigatório")

    categoria = campos.get("categoria", CATEGORIA_PADRAO)
    if categoria not in CATEGORIAS_VALIDAS:
        raise DadosInvalidos(f"Categoria inválida. Válidas: {list(CATEGORIAS_VALIDAS)}")

    return {
        "nome": nome,
        "descricao": validar_texto(campos.get("descricao", ""), "Descrição inválida"),
        "preco": preco,
        "estoque": estoque,
        "categoria": categoria,
    }


class ProdutoModel:
    """Produtos excluídos ficam com ativo = 0, para que os pedidos antigos mantenham o nome."""

    def __init__(self, obter_conexao):
        self.obter_conexao = obter_conexao

    def listar(self):
        return self.obter_conexao().execute(f"{SELECAO} ORDER BY id").fetchall()

    def buscar(self, produto_id):
        return self.obter_conexao().execute(
            f"{SELECAO} AND id = ?", (inteiro_para_sql(produto_id),)
        ).fetchone()

    def filtrar(self, termo, categoria, preco_min, preco_max):
        consulta, valores = SELECAO, []
        if termo:
            consulta += " AND (nome LIKE ? OR descricao LIKE ?)"
            valores += [f"%{termo}%"] * 2
        if categoria:
            consulta += " AND categoria = ?"
            valores.append(categoria)
        if preco_min is not None:
            consulta += " AND preco >= ?"
            valores.append(preco_min)
        if preco_max is not None:
            consulta += " AND preco <= ?"
            valores.append(preco_max)
        return self.obter_conexao().execute(f"{consulta} ORDER BY id", valores).fetchall()

    def criar(self, produto):
        return self.obter_conexao().execute(
            "INSERT INTO produtos (nome, descricao, preco, estoque, categoria)"
            " VALUES (:nome, :descricao, :preco, :estoque, :categoria)",
            self._parametros(produto),
        ).lastrowid

    def atualizar(self, produto_id, produto):
        """Devolve False se o produto não existir."""
        return self.obter_conexao().execute(
            "UPDATE produtos SET nome = :nome, descricao = :descricao, preco = :preco,"
            " estoque = :estoque, categoria = :categoria WHERE id = :id AND ativo = 1",
            {**self._parametros(produto), "id": inteiro_para_sql(produto_id)},
        ).rowcount > 0

    def excluir(self, produto_id):
        """Devolve False se o produto não existir."""
        return self.obter_conexao().execute(
            "UPDATE produtos SET ativo = 0 WHERE id = ? AND ativo = 1", (inteiro_para_sql(produto_id),)
        ).rowcount > 0

    @staticmethod
    def _parametros(produto):
        preco = float(produto["preco"])
        return {**produto, "preco": preco, "estoque": inteiro_para_sql(produto["estoque"])}
