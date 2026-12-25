from flask import Blueprint, jsonify, request

from controllers import category_controller
from middlewares.access import admin_only, authenticated
from views.category_view import render_category, render_category_with_count

category_bp = Blueprint('categories', __name__)


@category_bp.get('/categories')
@authenticated
def list_categories():
    return jsonify([
        render_category_with_count(category, count)
        for category, count in category_controller.list_categories()
    ])


@category_bp.post('/categories')
@admin_only
def create_category():
    return jsonify(render_category(category_controller.create_category(request.get_json()))), 201


@category_bp.put('/categories/<int:category_id>')
@admin_only
def update_category(category_id):
    category = category_controller.get_category(category_id)
    return jsonify(render_category(category_controller.update_category(category, request.get_json())))


@category_bp.delete('/categories/<int:category_id>')
@admin_only
def delete_category(category_id):
    category_controller.delete_category(category_id)
    return jsonify({'message': 'Categoria deletada'})
