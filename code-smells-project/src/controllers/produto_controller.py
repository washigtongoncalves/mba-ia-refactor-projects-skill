import logging

from src.models.erros import NaoEncontrado
from src.models.produto import validar_produto

logger = logging.getLogger(__name__)


class ProdutoController:
    def __init__(self, produtos):
        self.produtos = produtos

    def listar(self):
        return self.produtos.listar()

    def buscar(self, produto_id):
        """Devolve None se o produto não existir."""
        return self.produtos.buscar(produto_id)

    def filtrar(self, termo, categoria, preco_min, preco_max):
        return self.produtos.filtrar(termo, categoria, preco_min, preco_max)

    def criar(self, dados):
        produto_id = self.produtos.criar(validar_produto(dados))
        logger.info("Produto %s criado", produto_id)
        return produto_id

    def atualizar(self, produto_id, dados):
        # um produto inexistente responde 404 mesmo que os dados também sejam inválidos
        if self.produtos.buscar(produto_id) is None:
            raise NaoEncontrado("Produto não encontrado")
        if not self.produtos.atualizar(produto_id, validar_produto(dados)):
            raise NaoEncontrado("Produto não encontrado")
        logger.info("Produto %s atualizado", produto_id)

    def excluir(self, produto_id):
        if not self.produtos.excluir(produto_id):
            raise NaoEncontrado("Produto não encontrado")
        logger.info("Produto %s excluído", produto_id)
