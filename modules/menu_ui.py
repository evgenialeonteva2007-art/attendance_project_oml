from .service import Service, ValidationError
from .file_manager import FileManager


def print_main_menu():
    print("\n=== Учёт посещаемости ===")
    print("1. Добавить студента")
    print("2. Показать всех студентов")
    print("3. Добавить занятие")
    print("4. Показать все занятия")
    print("5. Экспорт студентов в CSV")
    print("6. Импорт студентов из CSV")
    print("7. Удалить студента")
    print("8. Отметить посещаемость")
    print("9. Посмотреть посещаемость занятия")
    print("10. Посмотреть посещаемость студента")
    print("11. Экспорт посещаемости в CSV")
    print("0. Выход")


def handle_add_student(service: Service):
    try:
        full_name = input("Введите ФИО: ")
        group_name = input("Введите группу: ")
        student = service.create_student(full_name, group_name)
        print(f"✔ Студент добавлен: {student}")
    except ValidationError as e:
        print(f"✖ Ошибка ввода: {e}")
    except ConnectionError as e:
        print(f"✖ Ошибка БД: {e}")


def handle_show_students(service: Service):
    try:
        students = service.list_students()
        if not students:
            print("Список студентов пуст.")
            return
        print("\nСписок студентов:")
        for s in students:
            print(f"  {s}")
    except ConnectionError as e:
        print(f"✖ Ошибка БД: {e}")


def handle_add_lesson(service: Service):
    try:
        date_str = input("Дата (ГГГГ-ММ-ДД): ")
        subject = input("Предмет: ")
        topic = input("Тема: ")
        lesson = service.create_lesson(date_str, subject, topic)
        print(f"✔ Занятие добавлено: {lesson}")
    except ValidationError as e:
        print(f"✖ Ошибка ввода: {e}")
    except ConnectionError as e:
        print(f"✖ Ошибка БД: {e}")


def handle_show_lessons(service: Service):
    try:
        lessons = service.list_lessons()
        if not lessons:
            print("Список занятий пуст.")
            return
        print("\nСписок занятий:")
        for l in lessons:
            print(f"  {l}")
    except ConnectionError as e:
        print(f"✖ Ошибка БД: {e}")


def handle_export(service: Service):
    students = service.list_students()
    FileManager.export_students_to_csv(students, "reports/students.csv")


def handle_import(service: Service):
    rows = FileManager.import_students_from_csv("data/students_sample.csv")
    count = 0
    for full_name, group_name in rows:
        try:
            service.create_student(full_name, group_name)
            count += 1
        except ValidationError as e:
            print(f"✖ Пропущено: {e}")
    print(f"✔ Импортировано: {count} записей.")


def handle_delete_student(service: Service):
    try:
        student_id_str = input("Введите ID студента для удаления: ")
        if not student_id_str.isdigit():
            print("✖ Ошибка: ID должен быть числом.")
            return

        student_id = int(student_id_str)
        # Проверим, есть ли такой студент (для красивого вывода)
        students = service.list_students()
        student_exists = any(s.id == student_id for s in students)

        if not student_exists:
            print(f"✖ Студент с ID {student_id} не найден.")
            return

        if service.delete_student(student_id):
            print(f"✔ Студент с ID {student_id} успешно удален.")
        else:
            print("✖ Не удалось удалить студента.")

    except ConnectionError as e:
        print(f"✖ Ошибка БД: {e}")

def handle_mark_attendance(service: Service):
    try:
        student_id = int(input("Введите ID студента: "))
        lesson_id = int(input("Введите ID занятия: "))
        print("1. Присутствовал")
        print("2. Отсутствовал")
        print("3. Опоздал")

        choice = input("Выберите статус: ")
        statuses = {
            "1": "present",
            "2": "absent",
            "3": "late"
        }

        status = statuses.get(choice)
        if status is None:
            print("Неверный статус.")
            return
        service.mark_attendance(student_id, lesson_id, status)
        print("Посещаемость успешно сохранена!")

    except ValueError:
        print("ID должны быть числами.")
    except (ValidationError, ConnectionError) as e:
        print(f"Ошибка: {e}")

def handle_show_lesson_attendance(service: Service):
    try:
        lesson_id = int(input("Введите ID занятия: "))
        records = service.get_lesson_attendance(lesson_id)

        if not records:
            print("Записей о посещаемости нет.")
            return

        for record in records:
            print(f"Студент: {record[0]} — Статус: {record[1]}")

    except ValueError:
        print("ID должен быть числом.")
    except ConnectionError as e:
        print(f"Ошибка БД: {e}")

def handle_show_student_attendance(service):
    try:
        student_id = int(input("ID студента: "))
        records = service.get_student_attendance(student_id)

        if not records:
            print("Записей нет.")
            return

        for record in records:
            print(record[0], "-", record[1])

    except ValueError:
        print("Введите число.")
    except ConnectionError as e:
        print("Ошибка БД:", e)
        
def handle_export_attendance(service: Service):
    try:
        lesson_id = int(input("Введите ID занятия: "))
        records = service.get_lesson_attendance(lesson_id)

        FileManager.export_attendance_to_csv(
            records,
            "reports/attendance.csv"
        )

    except ValueError:
        print("ID должен быть числом.")
    except ConnectionError as e:
        print(f"Ошибка БД: {e}")

def run_menu():
    service = Service()
    actions = {
        "1": handle_add_student,
        "2": handle_show_students,
        "3": handle_add_lesson,
        "4": handle_show_lessons,
        "5": handle_export,
        "6": handle_import,
        "7": handle_delete_student,
        "8": handle_mark_attendance,
        "9": handle_show_lesson_attendance,
        "10": handle_show_student_attendance,
        "11": handle_export_attendance,
    }
    while True:
        print_main_menu()
        choice = input("Выберите пункт: ").strip()
        if choice == "0":
            print("До свидания!")
            break
        action = actions.get(choice)
        if action is None:
            print("✖ Неверный пункт меню, попробуйте снова.")
            continue
        action(service)
