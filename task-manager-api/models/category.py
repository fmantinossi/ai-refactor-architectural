from sqlalchemy import func

from config.settings import DEFAULT_COLOR
from database import db
from models.base import CRUDMixin
from models.task import Task
from utils.dates import utcnow


class Category(CRUDMixin, db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300), nullable=True)
    color = db.Column(db.String(7), default=DEFAULT_COLOR)
    created_at = db.Column(db.DateTime, default=utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'color': self.color,
            'created_at': str(self.created_at),
        }

    @classmethod
    def list_with_task_counts(cls):
        rows = (db.session.query(cls, func.count(Task.id))
                .outerjoin(Task, Task.category_id == cls.id)
                .group_by(cls.id).order_by(cls.id).all())
        return [(category, count) for category, count in rows]
