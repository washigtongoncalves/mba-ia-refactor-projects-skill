import hashlib
import hmac
import re

from werkzeug.security import check_password_hash, generate_password_hash

from database import Record, db
from utils.clock import utc_now

ROLE_USER = 'user'
ROLE_ADMIN = 'admin'
ROLE_MANAGER = 'manager'
ROLES = (ROLE_USER, ROLE_ADMIN, ROLE_MANAGER)
MIN_PASSWORD_LENGTH = 4
EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$')
LEGACY_MD5_PATTERN = re.compile(r'[0-9a-f]{32}')


class User(Record):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=ROLE_USER)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    @classmethod
    def list_all(cls):
        return db.session.scalars(db.select(cls).order_by(cls.id)).all()

    @classmethod
    def find_by_email(cls, email):
        return db.session.scalars(db.select(cls).filter_by(email=email)).first()

    @classmethod
    def is_email_taken(cls, email, ignoring_id=None):
        user = cls.find_by_email(email)
        return user is not None and user.id != ignoring_id

    @property
    def is_admin(self):
        return self.role == ROLE_ADMIN

    @property
    def account_stamp(self):
        """Distingue esta conta de outra que venha a reutilizar o mesmo id."""
        return str(self.created_at)

    @property
    def has_legacy_password(self):
        return LEGACY_MD5_PATTERN.fullmatch(self.password) is not None

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        if self.has_legacy_password:
            # Contas criadas antes da troca do hash. O login converte para o formato novo.
            legacy_hash = hashlib.md5(password.encode(), usedforsecurity=False).hexdigest()
            return hmac.compare_digest(self.password, legacy_hash)
        return check_password_hash(self.password, password)

    def apply(self, fields):
        for name, value in fields.items():
            if name == 'password':
                self.set_password(value)
            else:
                setattr(self, name, value)
