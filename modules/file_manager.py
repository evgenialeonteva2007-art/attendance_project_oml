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
