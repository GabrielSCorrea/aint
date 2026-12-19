from sqlalchemy import Column, Float, Integer, func

from settings import MAX_GRADE, QUESTIONS, Base, engine, session


# the grade of each question of a sheet, the student is unknown to this service
class ExamGrade(Base):
    __tablename__ = "exam_grades"
    sheet_id = Column(Integer, primary_key=True)
    question_number = Column(Integer, primary_key=True)
    exam_id = Column(Integer, nullable=False)
    grade = Column(Float, nullable=False)

    def __repr__(self):
        return f"<ExamGrade(sheet_id={self.sheet_id}, question_number={self.question_number}, grade={self.grade})>"

    @staticmethod
    def validate(question_number, exam_id, grade):
        if question_number not in range(1, QUESTIONS + 1):
            return f"question number must be between 1 and {QUESTIONS}"

        if type(exam_id) is not int or exam_id < 1:
            return "invalid exam id"

        if type(grade) not in (int, float) or not 0 <= grade <= MAX_GRADE:
            return f"grade must be a number between 0 and {MAX_GRADE}"

        return None

    # creates the grade or replaces the previous one
    @classmethod
    def save(cls, sheet_id, question_number, exam_id, grade):
        session.merge(
            cls(
                sheet_id=sheet_id,
                question_number=question_number,
                exam_id=exam_id,
                grade=grade,
            )
        )
        session.commit()

    # the sheets with the number of questions already graded
    @classmethod
    def sheets(cls):
        return (
            session.query(cls.sheet_id, cls.exam_id, func.count(cls.question_number))
            .group_by(cls.sheet_id, cls.exam_id)
            .all()
        )

    @classmethod
    def for_sheet(cls, sheet_id):
        return (
            session.query(cls)
            .filter_by(sheet_id=sheet_id)
            .order_by(cls.question_number)
            .all()
        )


Base.metadata.create_all(engine)
