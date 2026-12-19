from os import path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, scoped_session, sessionmaker

DATABASE_FILE = path.join(path.dirname(path.abspath(__file__)), "admin.sqlite")
engine = create_engine(f"sqlite:///{DATABASE_FILE}", echo=False)

Base = declarative_base()
session = scoped_session(sessionmaker(bind=engine))

USER_SERVICE = "http://localhost:5001"
USER_API = USER_SERVICE + "/api"

PRINTING_SERVICE = "http://localhost:5003"
PRINTING_API = PRINTING_SERVICE + "/api"
ALREADY_PRINTED_FAULT = 2

PRESENCE_SERVICE = "http://localhost:5005"
PRESENCE_API = PRESENCE_SERVICE + "/api"
