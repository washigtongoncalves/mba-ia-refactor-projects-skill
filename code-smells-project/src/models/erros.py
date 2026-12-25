"""Erros de domínio. A tradução para HTTP fica em src/middlewares/erros.py."""


class ErroDominio(Exception):
    def __init__(self, mensagem):
        super().__init__(mensagem)
        self.mensagem = mensagem


class DadosInvalidos(ErroDominio):
    """A entrada não pode ser usada."""


class NaoEncontrado(ErroDominio):
    """O registro pedido não existe."""


class PedidoRecusado(ErroDominio):
    """A entrada é válida, mas a loja não pode atender o pedido."""


class CredenciaisInvalidas(ErroDominio):
    """Email ou senha não conferem."""


class BancoIndisponivel(ErroDominio):
    """O banco não respondeu à verificação de saúde."""
