from flask import Blueprint, jsonify

from src.routes.requisicao import ler_json

CAMPOS_PUBLICOS = ("id", "nome", "email", "tipo", "criado_em")
CAMPOS_LOGIN = ("id", "nome", "email", "tipo")


def serializar_usuario(usuario, campos=CAMPOS_PUBLICOS):
    return {campo: usuario[campo] for campo in campos}


def criar_rotas(controller, acesso):
    rotas = Blueprint("usuarios", __name__)

    @rotas.get("/usuarios")
    @acesso.administrador
    def listar():
        usuarios = [serializar_usuario(usuario) for usuario in controller.listar()]
        return jsonify({"dados": usuarios, "sucesso": True})

    @rotas.get("/usuarios/<int:usuario_id>")
    @acesso.dono_ou_admin("usuario_id")
    def buscar(usuario_id):
        return jsonify({"dados": serializar_usuario(controller.buscar(usuario_id)), "sucesso": True})

    @rotas.post("/usuarios")
    @acesso.sem_privilegio
    def criar():
        return jsonify({"dados": {"id": controller.criar(ler_json())}, "sucesso": True}), 201

    @rotas.post("/login")
    def entrar():
        usuario, token = controller.entrar(ler_json())
        return jsonify({
            "dados": serializar_usuario(usuario, CAMPOS_LOGIN),
            "token": token,
            "sucesso": True,
            "mensagem": "Login OK",
        })

    return rotas
