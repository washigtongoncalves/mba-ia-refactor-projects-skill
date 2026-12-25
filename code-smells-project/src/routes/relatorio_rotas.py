from flask import Blueprint, jsonify


def criar_rotas(controller, acesso):
    rotas = Blueprint("relatorios", __name__)

    @rotas.get("/relatorios/vendas")
    @acesso.administrador
    def vendas():
        return jsonify({"dados": controller.vendas(), "sucesso": True})

    return rotas
