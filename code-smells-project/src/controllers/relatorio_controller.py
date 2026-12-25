class RelatorioController:
    def __init__(self, relatorios):
        self.relatorios = relatorios

    def vendas(self):
        return self.relatorios.vendas()
