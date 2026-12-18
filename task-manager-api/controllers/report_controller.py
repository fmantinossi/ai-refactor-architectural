"""Relatórios agregados."""
from datetime import timedelta

from config.settings import HIGH_PRIORITY_MAX, RECENT_DAYS
from database import db
from models import Category, Task, User
from utils.dates import utcnow
from utils.errors import NotFoundError


def _rate(part, total):
    return round((part / total) * 100, 2) if total > 0 else 0


def summary_report():
    now = utcnow()
    since = now - timedelta(days=RECENT_DAYS)
    by_status = Task.count_by(Task.status)
    by_priority = Task.count_by(Task.priority)
    overdue = Task.overdue(now)

    return {
        'generated_at': str(now),
        'overview': {
            'total_tasks': sum(by_status.values()),
            'total_users': User.query.count(),
            'total_categories': Category.query.count(),
        },
        'tasks_by_status': {s: by_status.get(s, 0)
                            for s in ('pending', 'in_progress', 'done', 'cancelled')},
        'tasks_by_priority': {
            'critical': by_priority.get(1, 0), 'high': by_priority.get(2, 0),
            'medium': by_priority.get(3, 0), 'low': by_priority.get(4, 0),
            'minimal': by_priority.get(5, 0),
        },
        'overdue': {
            'count': len(overdue),
            'tasks': [{'id': t.id, 'title': t.title, 'due_date': str(t.due_date),
                       'days_overdue': (now - t.due_date).days} for t in overdue],
        },
        'recent_activity': {
            'tasks_created_last_7_days': Task.count_created_since(since),
            'tasks_completed_last_7_days': Task.count_done_since(since),
        },
        'user_productivity': [
            {'user_id': u.id, 'user_name': u.name, 'total_tasks': total,
             'completed_tasks': done, 'completion_rate': _rate(done, total)}
            for u, total, done in User.productivity()],
    }, 200


def user_report(user_id):
    user = db.session.get(User, user_id)
    if not user:
        raise NotFoundError('Usuário não encontrado')

    tasks = Task.for_user(user_id)
    now = utcnow()
    total = len(tasks)
    count = lambda status: sum(1 for t in tasks if t.status == status)  # noqa: E731
    done = count('done')
    return {
        'user': {'id': user.id, 'name': user.name, 'email': user.email},
        'statistics': {
            'total_tasks': total,
            'done': done,
            'pending': count('pending'),
            'in_progress': count('in_progress'),
            'cancelled': count('cancelled'),
            'overdue': sum(1 for t in tasks if t.is_overdue(now)),
            'high_priority': sum(1 for t in tasks if t.priority <= HIGH_PRIORITY_MAX),
            'completion_rate': _rate(done, total),
        },
    }, 200
