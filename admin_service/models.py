import datetime
import uuid

from sqlalchemy import Column, Date, ForeignKey, String
from sqlalchemy.orm import relationship

from settings import Base, engine, session


def new_id():
    return str(uuid.uuid4())


class Exam(Base):
    __tablename__ = "exams"
    id = Column(String, primary_key=True, default=new_id)
    date = Column(Date, nullable=False)
    course = Column(String, nullable=False)

    enrollments = relationship(
        "Enrollment", back_populates="exam", order_by="Enrollment.student_id"
    )

    def __repr__(self):
        return f"<Exam(id={self.id}, date='{self.date}', course='{self.course}')>"

    @property
    def student_ids(self):
        student_ids = []
        for enrollment in self.enrollments:
            student_ids.append(enrollment.student_id)

        return student_ids

    @classmethod
    def validate(cls, date, course):
        if not date:
            return "date is empty"

        try:
            exam_date = datetime.date.fromisoformat(date)
        except ValueError:
            return f"invalid date '{date}' (expected YYYY-MM-DD)"

        if not course:
            return "course is empty"

        # a course can only one exam in each day
        for exam in session.query(cls).filter_by(date=exam_date):
            if exam.course.casefold() == course.casefold():
                return f"{exam.course} already has an exam on {date}"

        return None

    @classmethod
    def all(cls):
        return session.query(cls).order_by(cls.date, cls.course).all()

    @classmethod
    def get(cls, exam_id):
        return session.get(cls, exam_id)

    @classmethod
    def create(cls, date, course):
        exam = cls(date=datetime.date.fromisoformat(date), course=course)

        session.add(exam)
        session.commit()

        return exam


class Enrollment(Base):
    __tablename__ = "enrollments"
    exam_id = Column(String, ForeignKey("exams.id"), primary_key=True)
    student_id = Column(String, primary_key=True)

    exam = relationship("Exam", back_populates="enrollments")

    def __repr__(self):
        return f"<Enrollment(exam_id={self.exam_id}, student_id={self.student_id})>"

    @classmethod
    def for_student(cls, student_id):
        return (
            session.query(cls)
            .join(cls.exam)
            .filter(cls.student_id == student_id)
            .order_by(Exam.date, Exam.course)
            .all()
        )

    @classmethod
    def bulk_create(cls, exam_id, student_ids):
        new_ids = []
        existing = session.query(cls).filter(cls.exam_id == exam_id)

        enrolled = []
        for enrollment in existing:
            enrolled.append(enrollment.student_id)

        for student_id in student_ids:
            if student_id not in enrolled:
                session.add(cls(exam_id=exam_id, student_id=student_id))
                enrolled.append(student_id)
                new_ids.append(student_id)

        session.commit()

        return new_ids


Base.metadata.create_all(engine)
