import uuid
from enum import IntEnum
from flask_bcrypt import Bcrypt
from flask_login import UserMixin
from sqlalchemy import Column, Integer, String
from sqlalchemy.exc import IntegrityError

from settings import Base, engine, session

bcrypt = Bcrypt()


class Role(IntEnum):
    ADMINISTRATOR = 0
    PROFESSOR = 1
    STUDENT = 2
    INVIGILATOR = 3
    SUPERUSER = 4


ROLES = []
for role in Role:
    if role != Role.SUPERUSER:
        ROLES.append(role.name.lower())


def new_id():
    return str(uuid.uuid4())


class User(UserMixin, Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=new_id)
    number = Column(String, nullable=False, unique=True)
    name = Column(String, nullable=False)
    password = Column(String, nullable=False)
    role = Column(Integer, nullable=False)

    def __repr__(self):
        return f"<User(id={self.id}, number='{self.number}', name='{self.name}', role='{self.role_name}')>"

    @property
    def role_name(self):
        return Role(self.role).name.lower()

    @property
    def is_superuser(self):
        return self.role == Role.SUPERUSER

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password, password)

    @staticmethod
    def hash_password(password):
        return bcrypt.generate_password_hash(password).decode("utf-8")

    @classmethod
    def validate(cls, number, name, password, role):
        if not number:
            return "card number is empty"
        if not (number.isascii() and number.isdigit()):
            return f"invalid card number '{number}' (only digits)"
        if not name:
            return "name is empty"
        if not password:
            return "password is empty"
        if role not in ROLES:
            return f"invalid role '{role}' (must be one of: {', '.join(ROLES)})"
        if cls.get_by_number(number):
            return f"card number '{number}' is already in use"

        return None

    @classmethod
    def all(cls):
        return session.query(cls).order_by(cls.number).all()

    @classmethod
    def with_role(cls, role):
        return (
            session.query(cls)
            .filter_by(role=Role[role.upper()])
            .order_by(cls.name)
            .all()
        )

    @classmethod
    def get(cls, user_id):
        return session.get(cls, user_id)

    @classmethod
    def get_by_number(cls, number):
        return session.query(cls).filter_by(number=number).first()

    @classmethod
    def authenticate(cls, number, password):
        user = cls.get_by_number(number)
        if user and user.check_password(password):
            return user

        return None

    @classmethod
    def create(cls, number, name, password, role):
        return cls.bulk_create([(number, name, password, role)])

    @classmethod
    def bulk_create(cls, users_data):
        for number, name, password, role in users_data:
            session.add(
                cls(
                    number=number,
                    name=name,
                    password=cls.hash_password(password),
                    role=Role[role.upper()],
                )
            )

        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            return False

        return True

    @classmethod
    def ensure_superuser(cls, number, name, password):
        # can only habe one super user
        if session.query(cls).filter_by(role=Role.SUPERUSER).first():
            return

        cls.create(number, name, password, Role.SUPERUSER.name)


Base.metadata.create_all(engine)
