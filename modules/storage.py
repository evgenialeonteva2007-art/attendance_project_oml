import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import date

import psycopg2
from psycopg2.extras import execute_values

#Настройки подключения (база, где она хранится, в лбщем данные)
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "attendance",
    "user": "postgres",
    "password": "monty1365",
}

# Считать ли опоздание посещением (для расчёта процента)
LATE_COUNTS_AS_VISIT = True

# Модели (предполагаемые из пунктов 1-5, так как я не знаю, как все выглядит,
# а мне надо было проверить как все работает)
@dataclass
class Student:
    id: str          # уникальный идентификатор
    full_name: str
    group: str

@dataclass
class Lesson:
    id: int
    date: date
    subject: str
    topic: str

# attendance: {(lesson_id, student_id): "present" | "absent" | "late"}
STATUSES = ("present", "absent", "late")


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


# Создание таблиц
def init_db():
    ddl = """
    CREATE TABLE IF NOT EXISTS students (
        id        TEXT PRIMARY KEY,
        full_name TEXT NOT NULL,
        grp       TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS lessons (
        id      INTEGER PRIMARY KEY,
        date    DATE NOT NULL,
        subject TEXT NOT NULL,
        topic   TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS attendance (
        lesson_id  INTEGER NOT NULL REFERENCES lessons(id)  ON DELETE CASCADE,
        student_id TEXT    NOT NULL REFERENCES students(id) ON DELETE CASCADE,
        status     TEXT    NOT NULL CHECK (status IN ('present','absent','late')),
        PRIMARY KEY (lesson_id, student_id)
    );
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(ddl)


# Сохранение журнала
def save_journal(students, lessons, attendance):
    """Сохраняет (с обновлением существующих записей) студентов,
    занятия и отметки посещаемости в одной транзакции."""
    with get_connection() as conn, conn.cursor() as cur:
        execute_values(
            cur,
            """INSERT INTO students (id, full_name, grp) VALUES %s
               ON CONFLICT (id) DO UPDATE
               SET full_name = EXCLUDED.full_name, grp = EXCLUDED.grp""",
            [(s.id, s.full_name, s.group) for s in students],
        )
        execute_values(
            cur,
            """INSERT INTO lessons (id, date, subject, topic) VALUES %s
               ON CONFLICT (id) DO UPDATE
               SET date = EXCLUDED.date, subject = EXCLUDED.subject,
                   topic = EXCLUDED.topic""",
            [(l.id, l.date, l.subject, l.topic) for l in lessons],
        )
        rows = [
            (lesson_id, student_id, status)
            for (lesson_id, student_id), status in attendance.items()
        ]
        if rows:
            execute_values(
                cur,
                """INSERT INTO attendance (lesson_id, student_id, status) VALUES %s
                   ON CONFLICT (lesson_id, student_id) DO UPDATE
                   SET status = EXCLUDED.status""",
                rows,
            )


#Загрузка журнала
def load_journal():
    """Возвращает (students, lessons, attendance) из БД."""
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute("SELECT id, full_name, grp FROM students ORDER BY full_name")
        students = [Student(*r) for r in cur.fetchall()]

        cur.execute("SELECT id, date, subject, topic FROM lessons ORDER BY date, id")
        lessons = [Lesson(*r) for r in cur.fetchall()]

        cur.execute("SELECT lesson_id, student_id, status FROM attendance")
        attendance = {(l, s): st for l, s, st in cur.fetchall()}
    return students, lessons, attendance


# Экспорт сводки в CSV
def export_summary_csv(path, students, lessons, attendance,
                       date_from=None, date_to=None):
    """Экспортирует сводку по каждому студенту: количество и процент посещений.
    Можно ограничить период датами date_from / date_to."""
    period_lessons = [
        l for l in lessons
        if (date_from is None or l.date >= date_from)
        and (date_to is None or l.date <= date_to)
    ]
    total = len(period_lessons)
    lesson_ids = {l.id for l in period_lessons}

    counts = defaultdict(lambda: dict.fromkeys(STATUSES, 0))
    for (lesson_id, student_id), status in attendance.items():
        if lesson_id in lesson_ids:
            counts[student_id][status] += 1

    # utf-8-sig, чтобы Excel корректно открывал русский текст
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow([
            "ID", "ФИО", "Группа", "Всего занятий",
            "Присутствовал", "Опоздал", "Отсутствовал", "Посещаемость, %",
        ])
        for s in students:
            c = counts[s.id]
            visits = c["present"] + (c["late"] if LATE_COUNTS_AS_VISIT else 0)
            percent = round(visits / total * 100, 1) if total else 0.0
            writer.writerow([
                s.id, s.full_name, s.group, total,
                c["present"], c["late"], c["absent"], percent,
            ])


# Пример использования!
if __name__ == "__main__":
    students = [
        Student("S001", "Иванов Иван Иванович", "ИС-21"),
        Student("S002", "Петрова Анна Сергеевна", "ИС-21"),
    ]
    lessons = [
        Lesson(1, date(2026, 9, 1), "Python", "Введение"),
        Lesson(2, date(2026, 9, 8), "Python", "Функции"),
    ]
    attendance = {
        (1, "S001"): "present",
        (1, "S002"): "late",
        (2, "S001"): "absent",
        (2, "S002"): "present",
    }

    init_db()
    save_journal(students, lessons, attendance)

    # Загрузка обратно из БД и экспорт
    st, ls, att = load_journal()
    export_summary_csv("attendance_summary.csv", st, ls, att)
    # За период:
    # export_summary_csv("sept.csv", st, ls, att, date(2026, 9, 1), date(2026, 9, 30))
    print("Готово: журнал сохранён, сводка в attendance_summary.csv")