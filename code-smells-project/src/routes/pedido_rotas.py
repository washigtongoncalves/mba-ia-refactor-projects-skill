from flask import Blueprint, jsonify

from src.routes.requisicao import ler_json


def criar_rotas(controller, acesso):
    rotas = Blueprint("pedidos", __name__)

    @rotas.post("/pedidos")
    @acesso.autenticado
    def criar():
        pedido = controller.criar(ler_json(), exigir_dono=acesso.exigir_dono)
        return jsonify({"dados": pedido, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201

    @rotas.get("/pedidos")
    @acesso.administrador
    def listar():
        return jsonify({"dados": controller.listar(), "sucesso": True})

    @rotas.get("/pedidos/usuario/<int:usuario_id>")
    @acesso.dono_ou_admin("usuario_id")
    def listar_do_usuario(usuario_id):
        return jsonify({"dados": controller.listar_do_usuario(usuario_id), "sucesso": True})

    @rotas.put("/pedidos/<int:pedido_id>/status")
    @acesso.administrador
    def atualizar_status(pedido_id):
        controller.atualizar_status(pedido_id, ler_json())
        return jsonify({"sucesso": True, "mensagem": "Status atualizado"})

    return rotas
