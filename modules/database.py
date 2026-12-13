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
                # Проверяем, удалилась ли хоть одна строка
                return cur.rowcount > 0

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
