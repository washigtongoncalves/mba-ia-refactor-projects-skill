"""Leitura do corpo e dos parâmetros da requisição."""
from flask import abort, jsonify, make_response, request
from werkzeug.exceptions import HTTPException

from src.models.erros import DadosInvalidos
from src.models.validacao import MENSAGEM_DADOS_INVALIDOS, validar_numero


def ler_json():
    """Mantém o código HTTP do Flask (400 ou 415) com o formato de erro da API."""
    try:
        return request.get_json()
    except HTTPException as erro:
        abort(make_response(jsonify({"erro": MENSAGEM_DADOS_INVALIDOS}), erro.code))


def ler_preco(nome):
    """Devolve None se o parâmetro não foi enviado ou está vazio. Zero é um valor válido."""
    texto = request.args.get(nome)
    if not texto:
        return None
    mensagem = f"{nome} inválido"
    try:
        return validar_numero(float(texto), mensagem)
    except ValueError as erro:
        raise DadosInvalidos(mensagem) from erro
