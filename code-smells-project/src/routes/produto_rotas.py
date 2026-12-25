from flask import Blueprint, jsonify, request

from src.routes.requisicao import ler_json, ler_preco

CAMPOS_PUBLICOS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")


def serializar_produto(produto):
    return {campo: produto[campo] for campo in CAMPOS_PUBLICOS}


def criar_rotas(controller, acesso):
    rotas = Blueprint("produtos", __name__)

    @rotas.get("/produtos")
    def listar():
        produtos = [serializar_produto(produto) for produto in controller.listar()]
        return jsonify({"dados": produtos, "sucesso": True})

    @rotas.get("/produtos/busca")
    def filtrar():
        encontrados = controller.filtrar(
            termo=request.args.get("q", ""),
            categoria=request.args.get("categoria"),
            preco_min=ler_preco("preco_min"),
            preco_max=ler_preco("preco_max"),
        )
        produtos = [serializar_produto(produto) for produto in encontrados]
        return jsonify({"dados": produtos, "total": len(produtos), "sucesso": True})

    @rotas.get("/produtos/<int:produto_id>")
    def buscar(produto_id):
        produto = controller.buscar(produto_id)
        if produto is None:
            return jsonify({"erro": "Produto não encontrado", "sucesso": False}), 404
        return jsonify({"dados": serializar_produto(produto), "sucesso": True})

    @rotas.post("/produtos")
    @acesso.administrador
    def criar():
        produto_id = controller.criar(ler_json())
        return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201

    @rotas.put("/produtos/<int:produto_id>")
    @acesso.administrador
    def atualizar(produto_id):
        controller.atualizar(produto_id, ler_json())
        return jsonify({"sucesso": True, "mensagem": "Produto atualizado"})

    @rotas.delete("/produtos/<int:produto_id>")
    @acesso.administrador
    def excluir(produto_id):
        controller.excluir(produto_id)
        return jsonify({"sucesso": True, "mensagem": "Produto deletado"})

    return rotas
