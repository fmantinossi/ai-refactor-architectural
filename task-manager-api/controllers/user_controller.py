"""Casos de uso de usuários e login."""
from config.settings import ADMIN_ROLE, DEFAULT_ROLE
from database import db
from middlewares.auth import current_user
from models import Task, User
from models.base import commit_or_fail
from services.token_service import issue_token
from utils.errors import (
    AuthenticationError, ConflictError, ForbiddenError, NotFoundError, ValidationError,
)
from utils.validators import (
    require_json, validate_email, validate_password, validate_role,
)


def _user_or_404(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise NotFoundError('Usuário não encontrado')
    return user


def list_users():
    result = []
    for user, task_count in User.list_with_task_counts():
        data = user.to_dict()
        data['task_count'] = task_count
        result.append(data)
    return result, 200


def get_user(user_id):
    user = _user_or_404(user_id)
    data = user.to_dict()
    data['tasks'] = [t.to_dict() for t in Task.for_user(user_id)]
    return data, 200


def create_user(data):
    require_json(data)
    name, email, password = data.get('name'), data.get('email'), data.get('password')
    role = data.get('role', DEFAULT_ROLE)
    if not name:
        raise ValidationError('Nome é obrigatório')
    if not email:
        raise ValidationError('Email é obrigatório')
    if not password:
        raise ValidationError('Senha é obrigatória')
    validate_email(email)
    validate_password(password)
    if User.find_by_email(email):
        raise ConflictError('Email já cadastrado')
    validate_role(role)
    if role != DEFAULT_ROLE:  # só admin autenticado pode criar contas privilegiadas
        caller = current_user()
        if not caller or caller['role'] != ADMIN_ROLE:
            raise ForbiddenError('Apenas administradores podem definir role')

    user = User(name=name, email=email, role=role)
    user.set_password(password)
    user.save('Erro ao criar usuário')
    return user.to_dict(), 201


def update_user(user_id, data, caller):
    user = _user_or_404(user_id)
    require_json(data)
    is_admin = caller['role'] == ADMIN_ROLE
    if not is_admin and caller['id'] != user.id:
        raise ForbiddenError('Você só pode alterar o seu próprio usuário')
    if not is_admin and ('role' in data or 'active' in data):
        raise ForbiddenError('Apenas administradores podem alterar role ou active')

    if 'name' in data:
        user.name = data['name']
    if 'email' in data:
        validate_email(data['email'])
        existing = User.find_by_email(data['email'])
        if existing and existing.id != user_id:
            raise ConflictError('Email já cadastrado')
        user.email = data['email']
    if 'password' in data:
        validate_password(data['password'], 'Senha muito curta')
        user.set_password(data['password'])
    if 'role' in data:
        user.role = validate_role(data['role'])
    if 'active' in data:
        if not isinstance(data['active'], bool):
            raise ValidationError('Valor de active inválido')
        user.active = data['active']

    commit_or_fail('Erro ao atualizar')
    return user.to_dict(), 200


def delete_user(user_id):
    user = _user_or_404(user_id)
    for task in Task.for_user(user_id):
        db.session.delete(task)
    user.remove('Erro ao deletar')  # tasks e usuário saem no mesmo commit
    return {'message': 'Usuário deletado com sucesso'}, 200


def list_user_tasks(user_id):
    _user_or_404(user_id)
    return [t.to_summary_dict() for t in Task.for_user(user_id)], 200


def login(data):
    require_json(data)
    email, password = data.get('email'), data.get('password')
    if not email or not password:
        raise ValidationError('Email e senha são obrigatórios')
    user = User.find_by_email(email)
    if not user or not user.check_password(password):
        raise AuthenticationError('Credenciais inválidas')
    if not user.active:
        raise ForbiddenError('Usuário inativo')
    return {'message': 'Login realizado com sucesso', 'user': user.to_dict(),
            'token': issue_token(user)}, 200
