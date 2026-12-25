"""Controle de acesso, aplicado só em produção.

Cada rota declara o seu nível. Em modo local os decoradores devolvem a rota sem alteração.
"""
import hmac
from dataclasses import dataclass
from functools import wraps
from typing import Optional

from flask import g, request

from src.models.usuario import TIPO_ADMIN, TIPO_CLIENTE

ESQUEMA = "bearer"


class NaoAutenticado(Exception):
    """Falta uma credencial válida (401)."""


class AcessoNegado(Exception):
    """A credencial não permite a operação (403)."""


@dataclass(frozen=True)
class Identidade:
    admin: bool
    usuario_id: Optional[int] = None


class Acesso:
    def __init__(self, producao, admin_token, tokens, usuarios):
        self.producao = producao
        self.admin_token = admin_token
        self.tokens = tokens
        self.usuarios = usuarios

    def autenticado(self, rota):
        return self._proteger(rota, lambda _: self._identificar())

    def administrador(self, rota):
        def verificar(_):
            if not self._identificar().admin:
                raise AcessoNegado()

        return self._proteger(rota, verificar)

    def somente_admin_token(self, rota):
        """Para operações destrutivas: nem o login de um administrador é aceito."""
        def verificar(_):
            if not self._e_admin_token(self._ler_credencial()):
                raise AcessoNegado()

        return self._proteger(rota, verificar)

    def dono_ou_admin(self, parametro):
        """Compara o usuário do token com o identificador que vem na URL."""
        def decorador(rota):
            def verificar(argumentos):
                self._identificar()
                self.exigir_dono(argumentos[parametro])

            return self._proteger(rota, verificar)

        return decorador

    def exigir_dono(self, usuario_id):
        """Usado dentro de uma rota autenticada, quando o dono vem no corpo da requisição."""
        if self.producao and not (g.identidade.admin or g.identidade.usuario_id == usuario_id):
            raise AcessoNegado()

    def sem_privilegio(self, rota):
        """O cadastro público cria apenas clientes."""
        def verificar(_):
            dados = request.get_json(silent=True)
            if isinstance(dados, dict) and dados.get("tipo") not in (None, TIPO_CLIENTE):
                raise AcessoNegado()

        return self._proteger(rota, verificar)

    def _proteger(self, rota, verificar):
        if not self.producao:
            return rota

        @wraps(rota)
        def protegida(**argumentos):
            verificar(argumentos)
            return rota(**argumentos)

        return protegida

    def _identificar(self):
        credencial = self._ler_credencial()
        if self._e_admin_token(credencial):
            g.identidade = Identidade(admin=True)
            return g.identidade
        usuario_id = self.tokens.ler(credencial) if credencial else None
        # o tipo vem do banco a cada requisição, para que um privilégio retirado pare de valer
        usuario = self.usuarios.buscar(usuario_id) if usuario_id is not None else None
        if usuario is None:
            raise NaoAutenticado()
        g.identidade = Identidade(admin=usuario["tipo"] == TIPO_ADMIN, usuario_id=usuario["id"])
        return g.identidade

    def _e_admin_token(self, credencial):
        if not self.admin_token or not credencial:
            return False
        return hmac.compare_digest(credencial.encode(), self.admin_token.encode())

    @staticmethod
    def _ler_credencial():
        esquema, _, credencial = request.headers.get("Authorization", "").partition(" ")
        return credencial.strip() if esquema.lower() == ESQUEMA else ""
