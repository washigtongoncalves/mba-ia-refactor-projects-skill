from flask import Blueprint, jsonify


def criar_rotas(controller, versao, ambiente):
    rotas = Blueprint("sistema", __name__)

    @rotas.get("/")
    def inicio():
        return jsonify({
            "mensagem": "Bem-vindo à API da Loja",
            "versao": versao,
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "pedidos": "/pedidos",
                "login": "/login",
                "relatorios": "/relatorios/vendas",
                "health": "/health",
            },
        })

    @rotas.get("/health")
    def saude():
        return jsonify({
            "status": "ok",
            "database": "connected",
            "counts": controller.verificar_saude(),
            "versao": versao,
            "ambiente": ambiente,
        })

    return rotas
