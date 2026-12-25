import logging
import sqlite3

from src.models.erros import DadosInvalidos
from src.models.senhas import conferir_senha, esta_em_texto_puro, gerar_hash
from src.models.validacao import MENSAGEM_DADOS_INVALIDOS, inteiro_para_sql, validar_objeto, validar_texto

logger = logging.getLogger(__name__)

TIPO_ADMIN = "admin"
TIPO_CLIENTE = "cliente"
MENSAGEM_CADASTRO_INCOMPLETO = "Nome, email e senha são obrigatórios"
MENSAGEM_LOGIN_INCOMPLETO = "Email e senha são obrigatórios"


def validar_cadastro(dados):
    if not dados:
        raise DadosInvalidos(MENSAGEM_DADOS_INVALIDOS)
    campos = validar_objeto(dados)
    informados = [campos.get(campo) for campo in ("nome", "email", "senha")]
    if not all(informados):
        raise DadosInvalidos(MENSAGEM_CADASTRO_INCOMPLETO)
    nome, email, senha = (validar_texto(valor, "Nome, email e senha devem ser textos") for valor in informados)
    if not (nome.strip() and email.strip() and senha.strip()):
        raise DadosInvalidos(MENSAGEM_CADASTRO_INCOMPLETO)
    return nome, email, senha


def validar_login(dados):
    campos = validar_objeto(dados)
    informados = [campos.get(campo) for campo in ("email", "senha")]
    if not all(informados):
        raise DadosInvalidos(MENSAGEM_LOGIN_INCOMPLETO)
    email, senha = (validar_texto(valor, "Email e senha devem ser textos") for valor in informados)
    return email, senha


class UsuarioModel:
    """Só autenticar() lê a senha gravada, e nenhum método a devolve."""

    def __init__(self, obter_conexao):
        self.obter_conexao = obter_conexao

    def listar(self):
        return self.obter_conexao().execute(
            "SELECT id, nome, email, tipo, criado_em FROM usuarios ORDER BY id"
        ).fetchall()

    def buscar(self, usuario_id):
        return self.obter_conexao().execute(
            "SELECT id, nome, email, tipo, criado_em FROM usuarios WHERE id = ?", (inteiro_para_sql(usuario_id),)
        ).fetchone()

    def criar(self, nome, email, senha):
        return self.obter_conexao().execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, gerar_hash(senha), TIPO_CLIENTE),
        ).lastrowid

    def autenticar(self, email, senha):
        """Devolve o usuário, ou None. O mesmo email pode ter mais de um cadastro."""
        candidatos = self.obter_conexao().execute(
            "SELECT id, senha FROM usuarios WHERE email = ? AND senha IS NOT NULL ORDER BY id", (email,)
        ).fetchall()
        for candidato in candidatos:
            if conferir_senha(candidato["senha"], senha):
                if esta_em_texto_puro(candidato["senha"]):
                    self._converter_senha(candidato["id"], candidato["senha"])
                return self.buscar(candidato["id"])
        return None

    def _converter_senha(self, usuario_id, senha_antiga):
        """Troca a senha em texto puro pelo hash. Uma falha aqui não impede o login."""
        try:
            self.obter_conexao().execute(
                "UPDATE usuarios SET senha = ? WHERE id = ? AND senha = ?",
                (gerar_hash(senha_antiga), usuario_id, senha_antiga),
            )
        except sqlite3.Error:
            logger.exception("Senha do usuário %s não convertida, nova tentativa no próximo login", usuario_id)
