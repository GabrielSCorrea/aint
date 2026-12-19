from enum import IntEnum

from flask_bcrypt import Bcrypt
from flask_login import UserMixin
from sqlalchemy import Column, Integer, String

from settings import Base, engine, session

bcrypt = Bcrypt()


class Role(IntEnum):
    ADMINISTRATOR = 0
    PROFESSOR = 1
    STUDENT = 2
    INVIGILATOR = 3
    SUPERUSER = 4


# the roles that can be given to a new user
ROLES = []
for role in Role:
    if role != Role.SUPERUSER:
        ROLES.append(role.name.lower())


class User(UserMixin, Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    password = Column(String, nullable=False)
    role = Column(Integer, nullable=False)

    def __repr__(self):
        return f"<User(id={self.id}, name='{self.name}', role='{self.role_name}')>"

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
    def validate(cls, name, password, role):
        if not name:
            return "name is empty"
        if not password:
            return "password is empty"
        if role not in ROLES:
            return f"invalid role '{role}' (must be one of: {', '.join(ROLES)})"
        if cls.get_by_name(name):
            return f"name '{name}' is already in use"

        return None

    @classmethod
    def all(cls):
        return session.query(cls).order_by(cls.id).all()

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
    def get_by_name(cls, name):
        return session.query(cls).filter_by(name=name).first()

    @classmethod
    def authenticate(cls, name, password):
        user = cls.get_by_name(name)
        if user and user.check_password(password):
            return user

        return None

    @classmethod
    def create(cls, name, password, role):
        user = cls(
            name=name, password=cls.hash_password(password), role=Role[role.upper()]
        )

        session.add(user)
        session.commit()

        return user

    @classmethod
    def bulk_create(cls, users_data):
        for name, password, role in users_data:
            session.add(
                cls(
                    name=name,
                    password=cls.hash_password(password),
                    role=Role[role.upper()],
                )
            )
        session.commit()

    @classmethod
    def ensure_superuser(cls, name, password):
        if session.query(cls).filter_by(role=Role.SUPERUSER).first():
            return

        if cls.get_by_name(name):
            raise ValueError(f"cannot create the super user, name '{name}' is in use")

        cls.create(name, password, Role.SUPERUSER.name)


Base.metadata.create_all(engine)
