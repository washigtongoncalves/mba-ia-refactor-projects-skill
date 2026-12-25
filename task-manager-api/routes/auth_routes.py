from flask import Blueprint, jsonify, request

from controllers import auth_controller
from middlewares.access import get_access_control
from views.user_view import render_user

auth_bp = Blueprint('auth', __name__)


@auth_bp.post('/login')
def login():
    user, token = auth_controller.login(request.get_json(), get_access_control().tokens)
    return jsonify({
        'message': 'Login realizado com sucesso',
        'user': render_user(user),
        'token': token,
    })
