import csv
import os


class FileManager:
    @staticmethod
    def export_students_to_csv(students, path: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["id", "full_name", "group_name"])
                for s in students:
                    writer.writerow([s.id, s.full_name, s.group_name])
            print(f"✔ Экспортировано в {path}")
        except OSError as e:
            print(f"✖ Ошибка записи файла: {e}")

    @staticmethod
    def import_students_from_csv(path: str) -> list:
        result = []
        try:
            with open(path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    result.append((row["full_name"], row["group_name"]))
        except FileNotFoundError:
            print(f"✖ Файл {path} не найден.")
        except (KeyError, csv.Error) as e:
            print(f"✖ Повреждённый файл или неверный формат: {e}")
        return result

    @staticmethod
    def export_attendance_to_csv(attendance, path: str):
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["student_id", "lesson_id", "status"])

                for item in attendance:
                    writer.writerow([
                        item.student_id,
                        item.lesson_id,
                        item.status
                    ])

            print(f"Посещаемость сохранена в {path}")

        except OSError as e:
            print(f"Ошибка записи файла: {e}")

    @staticmethod
    def import_attendance_from_csv(path: str) -> list:
        result = []

        try:
            with open(path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)

                for row in reader:
                    result.append((
                        int(row["student_id"]),
                        int(row["lesson_id"]),
                        row["status"]
                    ))

        except FileNotFoundError:
            print(f"Файл {path} не найден.")

        except (KeyError, ValueError, csv.Error) as e:
            print(f"Ошибка чтения файла: {e}")

        return result