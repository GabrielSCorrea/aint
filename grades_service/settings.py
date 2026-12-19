from os import path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, scoped_session, sessionmaker

DATABASE_FILE = path.join(path.dirname(path.abspath(__file__)), "grades.sqlite")
engine = create_engine(f"sqlite:///{DATABASE_FILE}", echo=False)

Base = declarative_base()
session = scoped_session(sessionmaker(bind=engine))

ADMIN_API = "http://localhost:5002/api"

QUESTIONS = 4
MAX_GRADE = 5

SERVICE_NAME = "grades_service"
LOG_API = "http://localhost:5008/api"
