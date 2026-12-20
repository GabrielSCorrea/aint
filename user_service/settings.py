from os import environ, path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, scoped_session, sessionmaker

SECRET_KEY = environ.get("SECRET_KEY", "dev-user-service-key")
# cookies are shared between ports, so each service needs its own cookie name
SESSION_COOKIE_NAME = "user_service_session"


SUPERUSER_NUMBER = environ.get("SUPERUSER_NUMBER", "0000")
SUPERUSER_NAME = environ.get("SUPERUSER_NAME", "superuser")
SUPERUSER_PASSWORD = environ.get("SUPERUSER_PASSWORD", "superuser")

DATABASE_FILE = path.join(path.dirname(path.abspath(__file__)), "users.sqlite")
engine = create_engine(f"sqlite:///{DATABASE_FILE}", echo=False)

Base = declarative_base()
session = scoped_session(sessionmaker(bind=engine))

SERVICE_NAME = "user_service"
LOG_API = "http://localhost:5008/api"
