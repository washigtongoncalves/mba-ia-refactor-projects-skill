import logging

from src.models.erros import NaoEncontrado
from src.models.pedido import STATUS_APROVADO, STATUS_CANCELADO, validar_pedido, validar_status

logger = logging.getLogger(__name__)


class PedidoController:
    def __init__(self, pedidos, notificacoes):
        self.pedidos = pedidos
        self.notificacoes = notificacoes

    def criar(self, dados, exigir_dono):
        """`exigir_dono` interrompe a criação se quem chama não puder comprar por esse usuário."""
        usuario_id, itens = validar_pedido(dados)
        exigir_dono(usuario_id)
        pedido = self.pedidos.criar(usuario_id, itens)
        logger.info("Pedido %s criado", pedido["pedido_id"])
        self.notificacoes.pedido_criado(pedido["pedido_id"], usuario_id)
        return pedido

    def listar(self):
        return self.pedidos.listar()

    def listar_do_usuario(self, usuario_id):
        return self.pedidos.listar(usuario_id)

    def atualizar_status(self, pedido_id, dados):
        status = validar_status(dados)
        if not self.pedidos.atualizar_status(pedido_id, status):
            raise NaoEncontrado("Pedido não encontrado")
        logger.info("Pedido %s mudou para %s", pedido_id, status)
        if status == STATUS_APROVADO:
            self.notificacoes.pedido_aprovado(pedido_id)
        elif status == STATUS_CANCELADO:
            self.notificacoes.pedido_cancelado(pedido_id)
