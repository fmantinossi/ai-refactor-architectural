"""Casos de uso de categorias."""
from config.settings import DEFAULT_COLOR
from database import db
from models import Category
from models.base import commit_or_fail
from utils.errors import NotFoundError, ValidationError
from utils.validators import require_json


def _category_or_404(cat_id):
    cat = db.session.get(Category, cat_id)
    if not cat:
        raise NotFoundError('Categoria não encontrada')
    return cat


def list_categories():
    result = []
    for category, task_count in Category.list_with_task_counts():
        data = category.to_dict()
        data['task_count'] = task_count
        result.append(data)
    return result, 200


def create_category(data):
    require_json(data)
    if not data.get('name'):
        raise ValidationError('Nome é obrigatório')
    category = Category(name=data['name'], description=data.get('description', ''),
                        color=data.get('color', DEFAULT_COLOR))
    category.save('Erro ao criar categoria')
    return category.to_dict(), 201


def update_category(cat_id, data):
    cat = _category_or_404(cat_id)
    require_json(data)
    for field in ('name', 'description', 'color'):
        if field in data:
            setattr(cat, field, data[field])
    commit_or_fail('Erro ao atualizar')
    return cat.to_dict(), 200


def delete_category(cat_id):
    _category_or_404(cat_id).remove('Erro ao deletar')
    return {'message': 'Categoria deletada'}, 200
