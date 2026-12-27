"""Keep a list of students in a file: add, find, enroll, drop and remove them."""

import csv
import json
import os
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


class StudentError(Exception):
    """A rule was broken. The message is shown to the user."""


@dataclass
class Student:
    student_id: str
    name: str
    department: str
    enrolled: bool = False

    def __str__(self):
        status = "enrolled" if self.enrolled else "not enrolled"
        return f"{self.student_id}  {self.name}  {self.department}  {status}"


class StudentDatabase:
    def __init__(self, path):
        self.path = Path(path)
        self._students = {}
        if self.path.exists():
            try:
                items = json.loads(self.path.read_text(encoding="utf-8"))
                self._students = {item["student_id"].upper(): Student(**item) for item in items}
            except (ValueError, TypeError, KeyError, AttributeError) as error:
                # Stop here: saving over a damaged file would lose the students in it.
                raise StudentError(f"{self.path} is damaged. It was not changed.") from error

    def _save(self, students):
        """Write a new file, then swap it in, so a crash never leaves half a file."""
        temporary = self.path.with_name(self.path.name + ".tmp")
        data = json.dumps([asdict(s) for s in students.values()], indent=2, ensure_ascii=False)
        temporary.write_text(data, encoding="utf-8")
        os.replace(temporary, self.path)
        self._students = students

    def _put(self, student):
        self._save({**self._students, student.student_id.upper(): student})

    def get(self, student_id):
        try:
            return self._students[student_id.strip().upper()]
        except KeyError:
            raise StudentError(f"No student has the ID {student_id.strip()}.") from None

    def add(self, student_id, name, department):
        student = Student(student_id.strip(), name.strip(), department.strip())
        if not (student.student_id and student.name and student.department):
            raise StudentError("ID, name and department are all needed.")
        if student.student_id.upper() in self._students:
            raise StudentError(f"The ID {student.student_id} is already used.")
        self._put(student)
        return student

    def set_enrolled(self, student_id, enrolled):
        student = self.get(student_id)
        if student.enrolled == enrolled:
            raise StudentError(f"{student.name} is {'already' if enrolled else 'not'} enrolled.")
        changed = Student(student.student_id, student.name, student.department, enrolled)
        self._put(changed)
        return changed

    def remove(self, student_id):
        student = self.get(student_id)
        self._save({key: s for key, s in self._students.items() if s is not student})
        return student

    def find(self, text=""):
        """Students with the text in their ID, name or department, sorted by ID."""
        text = text.strip().casefold()
        found = [s for s in self._students.values()
                 if any(text in value.casefold() for value in (s.student_id, s.name, s.department))]
        return sorted(found, key=lambda s: s.student_id.upper())

    def export_csv(self, path):
        students = self.find()
        try:
            # "x" refuses to overwrite a file. The BOM lets Excel read Bangla names.
            with open(path, "x", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow(["ID", "Name", "Department", "Enrolled"])
                writer.writerows([s.student_id, s.name, s.department, "yes" if s.enrolled else "no"] for s in students)
        except FileExistsError:
            raise StudentError(f"{path} already exists. Choose another name.") from None
        except OSError as error:
            raise StudentError(f"Could not write {path}: {error.strerror}.") from None
        return len(students)


MENU = """
1. Add a student
2. Show or search students
3. Enroll a student
4. Drop a student
5. Remove a student
6. Export to CSV
7. Exit"""


def run(database):
    while True:
        print(MENU)
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                print("Added:", database.add(input("ID: "), input("Name: "), input("Department: ")))
            elif choice == "2":
                found = database.find(input("Search (empty for all): "))
                print(*(found or ["No students found."]), sep="\n")
            elif choice in ("3", "4"):
                print("Saved:", database.set_enrolled(input("ID: "), choice == "3"))
            elif choice == "5":
                student = database.get(input("ID: "))
                if input(f"Remove {student.name}? (y/n): ").strip().lower() == "y":
                    database.remove(student.student_id)
                    print("Removed.")
            elif choice == "6":
                print(database.export_csv(input("File name: ").strip() or "students.csv"), "students exported.")
            elif choice == "7":
                return
            else:
                print("Choose a number from 1 to 7.")
        except StudentError as error:
            print(error)


def main():
    try:
        run(StudentDatabase(sys.argv[1] if len(sys.argv) > 1 else "students.json"))
    except StudentError as error:
        sys.exit(str(error))
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
