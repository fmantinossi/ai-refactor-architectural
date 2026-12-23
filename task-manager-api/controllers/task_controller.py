"""Casos de uso de tasks."""
from config.settings import ADMIN_ROLE, DEFAULT_PRIORITY, DEFAULT_STATUS
from models import Category, Task, User
from services.notification_service import notification_service
from utils.dates import utcnow
from utils.errors import ForbiddenError, NotFoundError, ValidationError
from utils.validators import (
    normalize_tags, parse_due_date, parse_int_arg, require_json, validate_priority,
    validate_status, validate_title,
)


def _task_or_404(task_id):
    task = Task.find_by_id(task_id)
    if not task:
        raise NotFoundError('Task não encontrada')
    return task


def _check_owner(owner_id, caller):
    """Só o dono da task ou um admin; task sem dono é restrita a admin."""
    if caller['role'] != ADMIN_ROLE and owner_id != caller['id']:
        raise ForbiddenError('Você só pode criar, alterar ou apagar as suas tasks')


def _check_user(user_id):
    if user_id:
        user = User.find_by_id(user_id)
        if not user:
            raise NotFoundError('Usuário não encontrado')
        return user
    return None


def _check_category(category_id):
    if category_id and not Category.find_by_id(category_id):
        raise NotFoundError('Categoria não encontrada')


def list_tasks():
    result = []
    for task in Task.list_with_relations():
        data = task.to_dict(include_overdue=True)
        data['user_name'] = task.user.name if task.user else None
        data['category_name'] = task.category.name if task.category else None
        result.append(data)
    return result, 200


def get_task(task_id):
    return _task_or_404(task_id).to_dict(include_overdue=True), 200


def create_task(data, caller):
    require_json(data)
    _check_owner(data.get('user_id'), caller)
    if not data.get('title'):
        raise ValidationError('Título é obrigatório')
    title = validate_title(data['title'])
    status = validate_status(data.get('status', DEFAULT_STATUS))
    priority = validate_priority(data.get('priority', DEFAULT_PRIORITY))
    user = _check_user(data.get('user_id'))
    _check_category(data.get('category_id'))
    due_date = parse_due_date(data.get('due_date'))

    task = Task(title=title, description=data.get('description', ''), status=status,
                priority=priority, user_id=data.get('user_id'),
                category_id=data.get('category_id'), due_date=due_date,
                tags=normalize_tags(data.get('tags')) or None)
    task.save('Erro ao criar task')
    if user:
        notification_service.notify_task_assigned(user, task)
    return task.to_dict(), 201


def update_task(task_id, data, caller):
    task = _task_or_404(task_id)
    _check_owner(task.user_id, caller)
    require_json(data)
    if 'user_id' in data:  # não-admin não transfere nem deixa a task sem dono
        _check_owner(data['user_id'], caller)

    if 'title' in data:
        task.title = validate_title(data['title'])
    if 'description' in data:
        task.description = data['description']
    if 'status' in data:
        task.status = validate_status(data['status'])
    if 'priority' in data:
        task.priority = validate_priority(data['priority'])
    if 'user_id' in data:
        _check_user(data['user_id'])
        task.user_id = data['user_id']
    if 'category_id' in data:
        _check_category(data['category_id'])
        task.category_id = data['category_id']
    if 'due_date' in data:
        task.due_date = parse_due_date(data['due_date'])
    if 'tags' in data:
        task.tags = normalize_tags(data['tags'])
    task.updated_at = utcnow()

    task.save('Erro ao atualizar')
    return task.to_dict(), 200


def delete_task(task_id, caller):
    task = _task_or_404(task_id)
    _check_owner(task.user_id, caller)
    task.remove('Erro ao deletar')
    return {'message': 'Task deletada com sucesso'}, 200


def search_tasks(args):
    priority = args.get('priority', '')
    user_id = args.get('user_id', '')
    tasks = Task.search(
        text=args.get('q', ''), status=args.get('status', ''),
        priority=parse_int_arg(priority, 'priority') if priority else None,
        user_id=parse_int_arg(user_id, 'user_id') if user_id else None)
    return [t.to_dict() for t in tasks], 200


def task_stats():
    by_status = Task.count_by(Task.status)
    total = sum(by_status.values())
    done = by_status.get('done', 0)
    return {
        'total': total,
        'pending': by_status.get('pending', 0),
        'in_progress': by_status.get('in_progress', 0),
        'done': done,
        'cancelled': by_status.get('cancelled', 0),
        'overdue': len(Task.overdue()),
        'completion_rate': round((done / total) * 100, 2) if total > 0 else 0,
    }, 200
