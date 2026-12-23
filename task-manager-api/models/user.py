from sqlalchemy import case, func
from werkzeug.security import check_password_hash, generate_password_hash

from config.settings import ADMIN_ROLE, DEFAULT_ROLE, PASSWORD_HASH_METHOD
from database import db
from models.base import CRUDMixin
from models.task import Task
from utils.dates import utcnow


class User(CRUDMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=DEFAULT_ROLE)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    def to_dict(self):
        """Representação pública: nunca inclui a senha/hash."""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'active': self.active,
            'created_at': str(self.created_at),
        }

    def set_password(self, pwd):
        self.password = generate_password_hash(pwd, method=PASSWORD_HASH_METHOD)

    def check_password(self, pwd):
        return check_password_hash(self.password, pwd)

    def is_admin(self):
        return self.role == ADMIN_ROLE

    def delete_with_tasks(self, error_message="Erro ao deletar"):
        """Remove o usuário e as tasks dele no mesmo commit."""
        for task in Task.for_user(self.id):
            db.session.delete(task)
        self.remove(error_message)

    @classmethod
    def find_by_email(cls, email):
        return cls.query.filter_by(email=email).first()

    @classmethod
    def list_with_task_counts(cls):
        rows = (db.session.query(cls, func.count(Task.id))
                .outerjoin(Task, Task.user_id == cls.id)
                .group_by(cls.id).order_by(cls.id).all())
        return [(user, count) for user, count in rows]

    @classmethod
    def productivity(cls):
        """(user, total_tasks, done_tasks) para todos os usuários em uma query."""
        done = func.sum(case((Task.status == 'done', 1), else_=0))
        rows = (db.session.query(cls, func.count(Task.id), done)
                .outerjoin(Task, Task.user_id == cls.id)
                .group_by(cls.id).order_by(cls.id).all())
        return [(user, total, int(completed or 0)) for user, total, completed in rows]
