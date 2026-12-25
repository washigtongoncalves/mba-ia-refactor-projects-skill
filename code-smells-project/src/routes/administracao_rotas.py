from flask import Blueprint, jsonify, request


def criar_rotas(controller, acesso):
    rotas = Blueprint("administracao", __name__)

    @rotas.post("/admin/reset-db")
    @acesso.somente_admin_token
    def apagar_dados():
        controller.apagar_dados()
        return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True})

    @rotas.post("/admin/query")
    @acesso.somente_admin_token
    def consultar():
        # JSON malformado mantém aqui a página de erro padrão do Flask, como sempre foi nesta rota
        linhas = controller.consultar(request.get_json())
        if linhas is None:
            return jsonify({"mensagem": "Query executada", "sucesso": True})
        return jsonify({"dados": linhas, "sucesso": True})

    return rotas
