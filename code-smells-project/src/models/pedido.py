import json
from collections import Counter

from src.database.transacao import transacao
from src.models.erros import DadosInvalidos, PedidoRecusado
from src.models.validacao import (
    MENSAGEM_DADOS_INVALIDOS,
    inteiro_para_sql,
    validar_identificador,
    validar_inteiro,
    validar_objeto,
)

STATUS_PENDENTE = "pendente"
STATUS_APROVADO = "aprovado"
STATUS_ENVIADO = "enviado"
STATUS_ENTREGUE = "entregue"
STATUS_CANCELADO = "cancelado"
STATUS_VALIDOS = (STATUS_PENDENTE, STATUS_APROVADO, STATUS_ENVIADO, STATUS_ENTREGUE, STATUS_CANCELADO)

NOME_PRODUTO_AUSENTE = "Desconhecido"


def validar_pedido(dados):
    """Devolve o identificador do usuário e a lista de pares (produto_id, quantidade)."""
    if not dados:
        raise DadosInvalidos(MENSAGEM_DADOS_INVALIDOS)
    campos = validar_objeto(dados)
    if not campos.get("usuario_id"):
        raise DadosInvalidos("Usuario ID é obrigatório")
    if not campos.get("itens"):
        raise DadosInvalidos("Pedido deve ter pelo menos 1 item")
    usuario_id = validar_identificador(campos["usuario_id"], "Usuario ID inválido")
    if not isinstance(campos["itens"], list):
        raise DadosInvalidos("Itens inválidos")
    return usuario_id, [_validar_item(item) for item in campos["itens"]]


def _validar_item(item):
    if not isinstance(item, dict):
        raise DadosInvalidos("Itens inválidos")
    if "produto_id" not in item:
        raise DadosInvalidos("Produto ID é obrigatório em cada item")
    if "quantidade" not in item:
        raise DadosInvalidos("Quantidade é obrigatória em cada item")
    produto_id = validar_identificador(item["produto_id"], "Produto ID inválido")
    quantidade = validar_inteiro(item["quantidade"], "Quantidade inválida")
    if quantidade <= 0:
        raise DadosInvalidos("Quantidade deve ser maior que zero")
    return produto_id, quantidade


def validar_status(dados):
    status = validar_objeto(dados).get("status")
    if status not in STATUS_VALIDOS:
        raise DadosInvalidos("Status inválido")
    return status


def calcular_total(itens, produtos):
    """Confere a disponibilidade e soma o pedido. `produtos` é um dicionário por id."""
    solicitado = Counter()
    total = 0
    for produto_id, quantidade in itens:
        produto = produtos.get(produto_id)
        if produto is None:
            raise PedidoRecusado(f"Produto {produto_id} não encontrado")
        # o mesmo produto pode aparecer em mais de um item
        solicitado[produto_id] += quantidade
        if produto["estoque"] < solicitado[produto_id]:
            raise PedidoRecusado(f"Estoque insuficiente para {produto['nome']}")
        total += produto["preco"] * quantidade
    return total, solicitado


class PedidoModel:
    def __init__(self, obter_conexao):
        self.obter_conexao = obter_conexao

    def criar(self, usuario_id, itens):
        """Grava o pedido, os itens e a baixa de estoque, ou não grava nada."""
        with transacao(self.obter_conexao()) as conexao:
            produtos = self._carregar_produtos(conexao, {produto_id for produto_id, _ in itens})
            total, solicitado = calcular_total(itens, produtos)
            usuario = conexao.execute(
                "SELECT id FROM usuarios WHERE id = ?", (inteiro_para_sql(usuario_id),)
            ).fetchone()
            if usuario is None:
                raise PedidoRecusado("Usuário não encontrado")

            pedido_id = conexao.execute(
                "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
                (usuario_id, STATUS_PENDENTE, total),
            ).lastrowid
            conexao.executemany(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                [(pedido_id, produto_id, quantidade, produtos[produto_id]["preco"]) for produto_id, quantidade in itens],
            )
            self._baixar_estoque(conexao, solicitado, produtos)
        return {"pedido_id": pedido_id, "total": total}

    @staticmethod
    def _carregar_produtos(conexao, produto_ids):
        linhas = conexao.execute(
            "SELECT id, nome, preco, estoque FROM produtos"
            " WHERE ativo = 1 AND id IN (SELECT value FROM json_each(?))",
            (json.dumps(sorted(produto_ids)),),
        )
        return {linha["id"]: linha for linha in linhas}

    @staticmethod
    def _baixar_estoque(conexao, solicitado, produtos):
        for produto_id, quantidade in solicitado.items():
            baixa = conexao.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
                (inteiro_para_sql(quantidade), produto_id, inteiro_para_sql(quantidade)),
            )
            if baixa.rowcount == 0:
                raise PedidoRecusado(f"Estoque insuficiente para {produtos[produto_id]['nome']}")

    def listar(self, usuario_id=None):
        """Todos os pedidos, ou só os de um usuário, com seus itens, em uma única consulta."""
        filtro, valores = "", ()
        if usuario_id is not None:
            filtro, valores = "WHERE pedido.usuario_id = ?", (inteiro_para_sql(usuario_id),)
        linhas = self.obter_conexao().execute(
            f"""
            SELECT pedido.id, pedido.usuario_id, pedido.status, pedido.total, pedido.criado_em,
                   item.id AS item_id, item.produto_id, item.quantidade, item.preco_unitario,
                   produto.id AS produto_encontrado, produto.nome AS produto_nome
            FROM pedidos pedido
            LEFT JOIN itens_pedido item ON item.pedido_id = pedido.id
            LEFT JOIN produtos produto ON produto.id = item.produto_id
            {filtro}
            ORDER BY pedido.id, item.id
            """,
            valores,
        )
        return self._agrupar_itens(linhas)

    @staticmethod
    def _agrupar_itens(linhas):
        pedidos = {}
        for linha in linhas:
            pedido = pedidos.setdefault(linha["id"], {
                "id": linha["id"],
                "usuario_id": linha["usuario_id"],
                "status": linha["status"],
                "total": linha["total"],
                "criado_em": linha["criado_em"],
                "itens": [],
            })
            if linha["item_id"] is not None:
                encontrado = linha["produto_encontrado"] is not None
                pedido["itens"].append({
                    "produto_id": linha["produto_id"],
                    "produto_nome": linha["produto_nome"] if encontrado else NOME_PRODUTO_AUSENTE,
                    "quantidade": linha["quantidade"],
                    "preco_unitario": linha["preco_unitario"],
                })
        return list(pedidos.values())

    def atualizar_status(self, pedido_id, status):
        """Devolve False se o pedido não existir."""
        return self.obter_conexao().execute(
            "UPDATE pedidos SET status = ? WHERE id = ?", (status, inteiro_para_sql(pedido_id))
        ).rowcount > 0
