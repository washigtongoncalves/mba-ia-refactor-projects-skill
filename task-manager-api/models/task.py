from database import Record, db
from utils.clock import utc_now

STATUS_PENDING = 'pending'
STATUS_IN_PROGRESS = 'in_progress'
STATUS_DONE = 'done'
STATUS_CANCELLED = 'cancelled'
STATUSES = (STATUS_PENDING, STATUS_IN_PROGRESS, STATUS_DONE, STATUS_CANCELLED)
FINAL_STATUSES = (STATUS_DONE, STATUS_CANCELLED)

MIN_TITLE_LENGTH = 3
MAX_TITLE_LENGTH = 200
MIN_PRIORITY = 1
MAX_PRIORITY = 5
DEFAULT_PRIORITY = 3
HIGH_PRIORITY_LIMIT = 2


class Task(Record):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(MAX_TITLE_LENGTH), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=STATUS_PENDING)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)

    user = db.relationship('User', backref='tasks')
    category = db.relationship('Category', backref='tasks')

    # Regras

    def apply(self, fields, now):
        for name, value in fields.items():
            if name == 'status':
                self.change_status(value, now)
            else:
                setattr(self, name, value)

    def change_status(self, status, now):
        if status != STATUS_DONE:
            self.completed_at = None
        elif self.status != STATUS_DONE:
            self.completed_at = now
        self.status = status

    def is_overdue(self, now):
        return self.due_date is not None and self.due_date < now and self.status not in FINAL_STATUSES

    @classmethod
    def overdue_condition(cls, now):
        """A mesma regra de is_overdue, para o banco filtrar."""
        return db.and_(cls.due_date < now, cls.status.not_in(FINAL_STATUSES))

    # Consultas

    @classmethod
    def list_with_names(cls):
        """Tasks com usuário e categoria já carregados, em uma única consulta."""
        return db.session.scalars(
            db.select(cls)
            .options(db.joinedload(cls.user), db.joinedload(cls.category))
            .order_by(cls.id)
        ).all()

    @classmethod
    def list_by_user(cls, user_id):
        return db.session.scalars(db.select(cls).filter_by(user_id=user_id).order_by(cls.id)).all()

    @classmethod
    def list_overdue(cls, now):
        return db.session.scalars(
            db.select(cls).where(cls.overdue_condition(now)).order_by(cls.id)
        ).all()

    @classmethod
    def search(cls, term='', status='', priority=None, user_id=None):
        query = db.select(cls)
        if term:
            query = query.where(db.or_(cls.title.like(f'%{term}%'), cls.description.like(f'%{term}%')))
        if status:
            query = query.where(cls.status == status)
        if priority is not None:
            query = query.where(cls.priority == priority)
        if user_id is not None:
            query = query.where(cls.user_id == user_id)
        return db.session.scalars(query.order_by(cls.id)).all()

    @classmethod
    def count_where(cls, *conditions):
        return db.session.scalar(db.select(db.func.count(cls.id)).where(*conditions))

    @classmethod
    def count_by(cls, column, *conditions):
        """Contagem agrupada por uma coluna: {valor: quantidade}."""
        rows = db.session.execute(
            db.select(column, db.func.count(cls.id)).where(*conditions).group_by(column)
        )
        return {value: count for value, count in rows}

    @classmethod
    def delete_by_user(cls, user_id):
        db.session.execute(db.delete(cls).where(cls.user_id == user_id))
