import logging

from src.models.administracao import validar_consulta

logger = logging.getLogger(__name__)


class AdministracaoController:
    def __init__(self, administracao):
        self.administracao = administracao

    def apagar_dados(self):
        self.administracao.apagar_dados()
        logger.warning("Banco de dados resetado")

    def consultar(self, dados):
        """Devolve as linhas, ou None se o comando não começar com SELECT."""
        return self.administracao.consultar(validar_consulta(dados))
