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

    # View attendance for a specific student
    def get_student_attendance(self, student_id: int) -> list:
        records = self.db.get_attendance_by_student(student_id)
        if not records:
            raise ValidationError("У этого студента пока нет записей о посещениях.")
        return records

    # View attendance for a period
    def get_period_attendance(self, start_date: str, end_date: str) -> list:
        try:
            datetime.strptime(start_date, "%Y-%m-%d")
            datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            raise ValidationError("Дата должна быть в формате ГГГГ-ММ-ДД.")
            
        records = self.db.get_attendance_by_period(start_date, end_date)
        if not records:
            raise ValidationError("За этот период занятий не найдено.")
        return records

    # method calculates statistics for 1 student
    def calculate_student_stats(self, student_id: int) -> dict:
        records = self.db.get_attendance_by_student(student_id)
        
        if not records:
            raise ValidationError("У этого студента пока нет записей о посещениях.")
        
        #Count statistics
        total_lessons = len(records)
        visited = 0
        late = 0
        absent = 0
    
        for row in records:
            status = row[3] 
            if status == 'present':
                visited += 1
            elif status == 'late':
                late += 1
                visited += 1  # Late ~~ present, not abcent
            elif status == 'absent':
                absent += 1

        percent = (visited / total_lessons) * 100
        
        return {
            "total": total_lessons,
            "visited": visited,
            "late": late,
            "absent": absent,
            "percent": round(percent, 2) # View: 0.00
        }

    def mark_attendance(self, student_id: int, lesson_id: int, status: str):
        if status not in ["present", "absent", "late"]:
            raise ValidationError("Неправильный статус посещаемости.")

        self.db.add_attendance(student_id, lesson_id, status)
        return Attendance(student_id, lesson_id, status)

    def get_lesson_attendance(self, lesson_id: int) -> list:
        return self.db.get_attendance_by_lesson(lesson_id)