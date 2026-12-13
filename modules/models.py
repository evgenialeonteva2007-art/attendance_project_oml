class Student:
    def __init__(self, student_id: int, full_name: str, group_name: str):
        self.id = student_id
        self.full_name = full_name
        self.group_name = group_name

    def __str__(self):
        return f"[{self.id}] {self.full_name} — группа {self.group_name}"


class Lesson:
    def __init__(self, lesson_id: int, lesson_date, subject: str, topic: str):
        self.id = lesson_id
        self.lesson_date = lesson_date
        self.subject = subject
        self.topic = topic

    def __str__(self):
        return f"[{self.id}] {self.lesson_date} | {self.subject}: {self.topic}"


class Attendance:
    def __init__(self, student_id, lesson_id, status: str):
        self.id = student_id
        self.id = lesson_id
        self.status = status

    def __str__(self):
        return f"Студент {self.student_id}, занятие {self.lesson_id}: {self.status}"