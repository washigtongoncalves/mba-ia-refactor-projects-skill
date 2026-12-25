import logging

from src.models.erros import CredenciaisInvalidas, NaoEncontrado
from src.models.usuario import validar_cadastro, validar_login

logger = logging.getLogger(__name__)


class UsuarioController:
    def __init__(self, usuarios, tokens):
        self.usuarios = usuarios
        self.tokens = tokens

    def listar(self):
        return self.usuarios.listar()

    def buscar(self, usuario_id):
        usuario = self.usuarios.buscar(usuario_id)
        if usuario is None:
            raise NaoEncontrado("Usuário não encontrado")
        return usuario

    def criar(self, dados):
        usuario_id = self.usuarios.criar(*validar_cadastro(dados))
        logger.info("Usuário %s criado", usuario_id)
        return usuario_id

    def entrar(self, dados):
        usuario = self.usuarios.autenticar(*validar_login(dados))
        if usuario is None:
            logger.warning("Login recusado")
            raise CredenciaisInvalidas("Email ou senha inválidos")
        logger.info("Login do usuário %s", usuario["id"])
        return usuario, self.tokens.emitir(usuario["id"])
