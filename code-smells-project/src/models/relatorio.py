from src.models.pedido import STATUS_APROVADO, STATUS_CANCELADO, STATUS_PENDENTE

# (faturamento acima de, percentual de desconto), da maior faixa para a menor
FAIXAS_DESCONTO = ((10000, 0.1), (5000, 0.05), (1000, 0.02))
CASAS_DECIMAIS = 2


def calcular_desconto(faturamento):
    for minimo, percentual in FAIXAS_DESCONTO:
        if faturamento > minimo:
            return faturamento * percentual
    return 0


class RelatorioModel:
    def __init__(self, obter_conexao):
        self.obter_conexao = obter_conexao

    def vendas(self):
        """Pedidos cancelados são contados, mas não entram no faturamento nem no ticket médio."""
        linha = self.obter_conexao().execute(
            """
            SELECT COUNT(*) AS total_pedidos,
                   SUM(CASE WHEN status IS NOT :cancelado THEN total END) AS faturamento,
                   COUNT(CASE WHEN status = :pendente THEN 1 END) AS pendentes,
                   COUNT(CASE WHEN status = :aprovado THEN 1 END) AS aprovados,
                   COUNT(CASE WHEN status = :cancelado THEN 1 END) AS cancelados
            FROM pedidos
            """,
            {"pendente": STATUS_PENDENTE, "aprovado": STATUS_APROVADO, "cancelado": STATUS_CANCELADO},
        ).fetchone()
        faturamento = linha["faturamento"] or 0
        desconto = calcular_desconto(faturamento)
        pedidos_faturados = linha["total_pedidos"] - linha["cancelados"]
        ticket_medio = faturamento / pedidos_faturados if pedidos_faturados else 0
        return {
            "total_pedidos": linha["total_pedidos"],
            "faturamento_bruto": round(faturamento, CASAS_DECIMAIS),
            "desconto_aplicavel": round(desconto, CASAS_DECIMAIS),
            "faturamento_liquido": round(faturamento - desconto, CASAS_DECIMAIS),
            "pedidos_pendentes": linha["pendentes"],
            "pedidos_aprovados": linha["aprovados"],
            "pedidos_cancelados": linha["cancelados"],
            "ticket_medio": round(ticket_medio, CASAS_DECIMAIS),
        }
