import datetime

from sqlalchemy import Column, DateTime, Integer
from sqlalchemy.exc import IntegrityError

from settings import Base, engine, session


# the keys guarantee one sheet per student in each exam and one student per sheet
class Attendance(Base):
    __tablename__ = "attendances"
    exam_id = Column(Integer, primary_key=True)
    student_id = Column(Integer, primary_key=True)
    sheet_id = Column(Integer, nullable=False, unique=True)
    date = Column(DateTime, nullable=False)

    def __repr__(self):
        return f"<Attendance(exam_id={self.exam_id}, student_id={self.student_id}, sheet_id={self.sheet_id})>"

    @classmethod
    def get(cls, exam_id, student_id):
        return session.get(cls, (exam_id, student_id))

    @classmethod
    def all(cls):
        return session.query(cls).order_by(cls.exam_id, cls.student_id).all()

    @classmethod
    def for_exam(cls, exam_id):
        return session.query(cls).filter_by(exam_id=exam_id).all()

    @classmethod
    def for_student(cls, student_id):
        return session.query(cls).filter_by(student_id=student_id).all()

    @classmethod
    def for_sheet(cls, sheet_id):
        return session.query(cls).filter_by(sheet_id=sheet_id).first()

    # returns None if the student or the sheet was registered in the meantime
    @classmethod
    def create(cls, exam_id, student_id, sheet_id):
        attendance = cls(
            exam_id=exam_id,
            student_id=student_id,
            sheet_id=sheet_id,
            date=datetime.datetime.now(),
        )

        session.add(attendance)
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            return None

        return attendance

    def delete(self):
        session.delete(self)
        session.commit()


Base.metadata.create_all(engine)
