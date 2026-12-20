from os import path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, scoped_session, sessionmaker

DATABASE_FILE = path.join(path.dirname(path.abspath(__file__)), "admin.sqlite")
engine = create_engine(f"sqlite:///{DATABASE_FILE}", echo=False)

Base = declarative_base()
session = scoped_session(sessionmaker(bind=engine))

PRINTING_SERVICE = "http://localhost:5003"
PRINTING_API = PRINTING_SERVICE + "/api"
ALREADY_PRINTED_FAULT = 2
NOT_PRINTED_FAULT = 3

PRESENCE_SERVICE = "http://localhost:5005"
PRESENCE_API = PRESENCE_SERVICE + "/api"

CORRECTION_API = "http://localhost:5004/api"
GRADES_API = "http://localhost:5007/api"

SERVICE_NAME = "admin_service"
LOG_API = "http://localhost:5008/api"
