from sqlalchemy import func
from sqlalchemy.orm import joinedload

from config.settings import CLOSED_STATUSES, DEFAULT_PRIORITY, DEFAULT_STATUS
from database import db
from models.base import CRUDMixin
from utils.dates import utcnow


class Task(CRUDMixin, db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=DEFAULT_STATUS)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship('User', backref='tasks')
    category = db.relationship('Category', backref='tasks')

    # --- regras da entidade -------------------------------------------------
    def is_overdue(self, now=None):
        return bool(self.due_date and self.due_date < (now or utcnow())
                    and self.status not in CLOSED_STATUSES)

    def to_dict(self, include_overdue=False):
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'created_at': str(self.created_at),
            'updated_at': str(self.updated_at),
            'due_date': str(self.due_date) if self.due_date else None,
            'tags': self.tags.split(',') if self.tags else [],
        }
        if include_overdue:
            data['overdue'] = self.is_overdue()
        return data

    def to_summary_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'created_at': str(self.created_at),
            'due_date': str(self.due_date) if self.due_date else None,
            'overdue': self.is_overdue(),
        }

    # --- consultas ----------------------------------------------------------
    @classmethod
    def list_with_relations(cls):
        """Tasks com usuário e categoria em uma única query (sem N+1)."""
        return cls.query.options(joinedload(cls.user), joinedload(cls.category)).all()

    @classmethod
    def search(cls, text=None, status=None, priority=None, user_id=None):
        query = cls.query
        if text:
            query = query.filter(db.or_(cls.title.like(f'%{text}%'),
                                        cls.description.like(f'%{text}%')))
        if status:
            query = query.filter(cls.status == status)
        if priority is not None:
            query = query.filter(cls.priority == priority)
        if user_id is not None:
            query = query.filter(cls.user_id == user_id)
        return query.all()

    @classmethod
    def count_by(cls, column):
        """Contagem agrupada por coluna (ex.: status, priority) -> dict."""
        return dict(db.session.query(column, func.count(cls.id)).group_by(column).all())

    @classmethod
    def overdue(cls, now=None):
        return cls.query.filter(
            cls.due_date.isnot(None), cls.due_date < (now or utcnow()),
            cls.status.not_in(CLOSED_STATUSES)).order_by(cls.id).all()

    @classmethod
    def count_created_since(cls, since):
        return cls.query.filter(cls.created_at >= since).count()

    @classmethod
    def count_done_since(cls, since):
        return cls.query.filter(cls.status == 'done', cls.updated_at >= since).count()

    @classmethod
    def for_user(cls, user_id):
        return cls.query.filter_by(user_id=user_id).all()
