import logging

logger = logging.getLogger(__name__)


class NotificacoesSimuladas:
    """Só registra no log o que seria enviado. Um envio real substitui esta classe em src/app.py."""

    def pedido_criado(self, pedido_id, usuario_id):
        logger.info("[simulado] Email: pedido %s criado para o usuário %s", pedido_id, usuario_id)
        logger.info("[simulado] SMS: seu pedido %s foi recebido", pedido_id)
        logger.info("[simulado] Push: novo pedido %s recebido pelo sistema", pedido_id)

    def pedido_aprovado(self, pedido_id):
        logger.info("[simulado] Pedido %s foi aprovado. Preparar envio.", pedido_id)

    def pedido_cancelado(self, pedido_id):
        logger.info("[simulado] Pedido %s cancelado. Devolver estoque.", pedido_id)
