import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()


class DatabaseManager:
    def __init__(self):
        self.conn_params = {
            "host": os.getenv("DB_HOST"),
            "port": os.getenv("DB_PORT"),
            "dbname": os.getenv("DB_NAME"),
            "user": os.getenv("DB_USER"),
            "password": os.getenv("DB_PASSWORD"),
        }

    def _connect(self):
        try:
            return psycopg2.connect(**self.conn_params)
        except psycopg2.OperationalError as e:
            raise ConnectionError(f"Не удалось подключиться к БД: {e}")

    def add_student(self, full_name: str, group_name: str) -> int:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO students (full_name, group_name) "
                    "VALUES (%s, %s) RETURNING id;",
                    (full_name, group_name),
                )
                return cur.fetchone()[0]

    def get_all_students(self) -> list:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, full_name, group_name FROM students ORDER BY id;"
                )
                return cur.fetchall()

    def add_lesson(self, lesson_date, subject: str, topic: str) -> int:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO lessons (lesson_date, subject, topic) "
                    "VALUES (%s, %s, %s) RETURNING id;",
                    (lesson_date, subject, topic),
                )
                return cur.fetchone()[0]

    def get_all_lessons(self) -> list:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, lesson_date, subject, topic FROM lessons ORDER BY lesson_date;"
                )
                return cur.fetchall()

    def delete_student(self, student_id: int):
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM students WHERE id = %s;", (student_id,))
                return cur.rowcount > 0

    # method request data about attendance of 1 student for whole time
    # Structure: | Date | Subject | Topic | Attendance Status |
    def get_attendance_by_student(self, student_id: int) -> list:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    -- set structure
                    SELECT l.lesson_date, l.subject, l.topic, a.status 
                    FROM attendance a
                    -- connect attendance with lessons to get subject and date
                    JOIN lessons l ON a.lesson_id = l.id
                    WHERE a.student_id = %s
                    ORDER BY l.lesson_date DESC;
                    """,
                    (student_id,)
                )
                return cur.fetchall()

    # method request data about attendance for period from start to end
    # Structure: | Student Name | Group | Date | Subject | Attendance Status |
    def get_attendance_by_period(self, start_date, end_date) -> list:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    -- set structure
                    SELECT s.full_name, s.group_name, l.lesson_date, l.subject, a.status 
                    FROM attendance a
                    -- add students
                    JOIN students s ON a.student_id = s.id
                    -- add lessons
                    JOIN lessons l ON a.lesson_id = l.id
                    WHERE l.lesson_date BETWEEN %s AND %s
                    ORDER BY l.lesson_date DESC, s.full_name;
                    """,
                    (start_date, end_date)
                )
                return cur.fetchall()

    def add_attendance(self, student_id: int, lesson_id: int, status: str):
        if status not in ["present", "absent", "late"]:
            raise ValueError("Неправильный статус")
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO attendance (student_id, lesson_id, status)
                    VALUES (%s, %s, %s);
                    """,
                    (student_id, lesson_id, status)
                )

    def get_attendance_by_lesson(self, lesson_id: int):
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT students.full_name, attendance.status
                    FROM attendance
                    JOIN students ON attendance.student_id = students.id
                    WHERE attendance.lesson_id = %s;
                    """,
                    (lesson_id,)
                )
                return cur.fetchall()

    def get_student_attendance(self, student_id: int):
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT lessons.subject, attendance.status
                    FROM attendance
                    JOIN lessons ON attendance.lesson_id = lessons.id
                    WHERE attendance.student_id = %s;
                    """,
                    (student_id,)
                )
                return cur.fetchall()