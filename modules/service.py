from datetime import datetime
from .database import DatabaseManager
from .models import Student, Lesson, Attendance


class ValidationError(Exception):
    pass


class Service:
    def __init__(self):
        self.db = DatabaseManager()

    def create_student(self, full_name: str, group_name: str) -> Student:
        full_name = full_name.strip()
        group_name = group_name.strip()
        if len(full_name) < 3:
            raise ValidationError("ФИО слишком короткое (минимум 3 символа).")
        if not group_name:
            raise ValidationError("Название группы не может быть пустым.")

        new_id = self.db.add_student(full_name, group_name)
        return Student(new_id, full_name, group_name)

    def list_students(self) -> list:
        return [Student(*row) for row in self.db.get_all_students()]

    def delete_student(self, student_id: int) -> bool:
        return self.db.delete_student(student_id)

    def create_lesson(self, date_str: str, subject: str, topic: str) -> Lesson:
        try:
            lesson_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            raise ValidationError("Дата должна быть в формате ГГГГ-ММ-ДД.")

        subject = subject.strip()
        topic = topic.strip()
        if not subject or not topic:
            raise ValidationError("Предмет и тема не могут быть пустыми.")

        new_id = self.db.add_lesson(lesson_date, subject, topic)
        return Lesson(new_id, lesson_date, subject, topic)

    def list_lessons(self) -> list:
        return [Lesson(*row) for row in self.db.get_all_lessons()]

    
    def mark_attendance(self, student_id: int, lesson_id: int, status: str):
        if status not in ["present", "absent", "late"]:
            raise ValidationError("Неправильный статус посещаемости.")

        self.db.add_attendance(student_id, lesson_id, status)
        return Attendance(student_id, lesson_id, status)

    def get_lesson_attendance(self, lesson_id: int) -> list:
        return self.db.get_attendance_by_lesson(lesson_id)

    def get_student_attendance(self, student_id: int) -> list:
        return self.db.get_student_attendance(student_id)

