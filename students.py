"""
Student Records Manager
========================
Menu-driven CRUD application for managing student records
stored in a local SQLite database (students.db).

Operations:
  1) Add a new student
  2) View all students
  3) Update a student record
  4) Delete a student record
  5) Exit
"""

import sqlite3
import os

DB_FILE = "students.db"


# ── Database Setup ─────────────────────────────────────────────────────────────
def connect_db() -> sqlite3.Connection:
    """
    Connect to the SQLite database file.
    Creates the file and the students table if they do not already exist.
    Returns the open connection object.
    """
    conn = sqlite3.connect(DB_FILE)
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id    INTEGER PRIMARY KEY AUTOINCREMENT,
                name  TEXT    NOT NULL,
                grade TEXT    NOT NULL,
                email TEXT    NOT NULL
            )
        """)
        conn.commit()
    except sqlite3.Error as e:
        conn.close()
        raise RuntimeError(f"Failed to initialise database: {e}")
    return conn


# ── Input Helpers ──────────────────────────────────────────────────────────────
def get_nonempty(prompt: str) -> str:
    """Prompt until the user enters a non-empty string."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("  This field cannot be empty. Please try again.")


def get_valid_email(prompt: str) -> str:
    """Prompt until the user enters a string that contains an '@' symbol."""
    while True:
        email = input(prompt).strip()
        if "@" in email and "." in email.split("@")[-1]:
            return email
        print("  Invalid email — must contain '@' and a domain (e.g. user@example.com).")


def get_integer(prompt: str) -> int | None:
    """
    Prompt for an integer.
    Returns the integer value, or None if the input is not a valid integer.
    """
    try:
        return int(input(prompt).strip())
    except ValueError:
        print("  Invalid input — please enter a whole number.")
        return None


# ── CRUD Operations ────────────────────────────────────────────────────────────
def add_student(conn: sqlite3.Connection) -> None:
    """
    Prompt for student details and insert a new row into the students table.
    Validates that the name and grade are non-empty and the email contains '@'.
    """
    print("\n--- Add Student ---")
    name  = get_nonempty("  Name  : ")
    grade = get_nonempty("  Grade : ").upper()
    email = get_valid_email("  Email : ")

    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO students (name, grade, email) VALUES (?, ?, ?)",
            (name, grade, email),
        )
        conn.commit()
        print(f"\n  Student '{name}' added (ID {cursor.lastrowid}).")
    except sqlite3.Error as e:
        print(f"  Database error while adding student: {e}")


def view_students(conn: sqlite3.Connection) -> None:
    """
    Retrieve and display all rows from the students table.
    Prints a formatted table, or a notice if no records exist.
    """
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students ORDER BY id")
        rows = cursor.fetchall()
    except sqlite3.Error as e:
        print(f"  Database error while fetching students: {e}")
        return

    if not rows:
        print("\n  No student records found.")
        return

    print("\n--- All Students ---")
    print(f"  {'ID':<6} {'Name':<22} {'Grade':<8} Email")
    print("  " + "-" * 58)
    for row in rows:
        print(f"  {row[0]:<6} {row[1]:<22} {row[2]:<8} {row[3]}")


def update_student(conn: sqlite3.Connection) -> None:
    """
    Look up a student by ID and update their name, grade, and/or email.
    Pressing Enter at any field keeps the existing value.
    Validates the new email if one is provided.
    """
    view_students(conn)
    print("\n--- Update Student ---")

    student_id = get_integer("  Enter student ID to update: ")
    if student_id is None:
        return

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
        row = cursor.fetchone()
    except sqlite3.Error as e:
        print(f"  Database error: {e}")
        return

    if not row:
        print(f"  No student found with ID {student_id}.")
        return

    print(f"\n  Current record — {row[1]} | {row[2]} | {row[3]}")
    print("  (Press Enter to keep the existing value.)\n")

    name  = input(f"  Name  [{row[1]}]: ").strip() or row[1]
    grade = (input(f"  Grade [{row[2]}]: ").strip().upper()) or row[2]

    # Only validate if the user typed something for email
    raw_email = input(f"  Email [{row[3]}]: ").strip()
    if raw_email:
        if "@" not in raw_email or "." not in raw_email.split("@")[-1]:
            print("  Invalid email — update cancelled.")
            return
        email = raw_email
    else:
        email = row[3]

    try:
        cursor.execute(
            "UPDATE students SET name = ?, grade = ?, email = ? WHERE id = ?",
            (name, grade, email, student_id),
        )
        conn.commit()
        print(f"\n  Student ID {student_id} updated successfully.")
    except sqlite3.Error as e:
        print(f"  Database error while updating: {e}")


def delete_student(conn: sqlite3.Connection) -> None:
    """
    Look up a student by ID and delete their record after user confirmation.
    Cancels the operation if the user does not confirm.
    """
    view_students(conn)
    print("\n--- Delete Student ---")

    student_id = get_integer("  Enter student ID to delete: ")
    if student_id is None:
        return

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
        row = cursor.fetchone()
    except sqlite3.Error as e:
        print(f"  Database error: {e}")
        return

    if not row:
        print(f"  No student found with ID {student_id}.")
        return

    confirm = input(
        f"  Delete '{row[1]}' (ID {student_id}, {row[3]})? [Y/N]: "
    ).strip().lower()

    if confirm not in ("y", "yes"):
        print("  Deletion cancelled.")
        return

    try:
        cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
        conn.commit()
        print(f"  Student ID {student_id} deleted.")
    except sqlite3.Error as e:
        print(f"  Database error while deleting: {e}")


# ── Menu ───────────────────────────────────────────────────────────────────────
def print_menu() -> None:
    print("\n========================================")
    print("       Student Records Manager")
    print("========================================")
    print("  1) Add a new student")
    print("  2) View all students")
    print("  3) Update a student record")
    print("  4) Delete a student record")
    print("  5) Exit")
    print("========================================")


# ── Main ───────────────────────────────────────────────────────────────────────
def main() -> None:
    """
    Connect to the database, then run the menu loop until the user exits.
    Closes the database connection cleanly on exit.
    """
    try:
        conn = connect_db()
        print(f"Connected to '{DB_FILE}'.")
    except RuntimeError as e:
        print(e)
        return

    ACTIONS = {
        "1": add_student,
        "2": view_students,
        "3": update_student,
        "4": delete_student,
    }

    while True:
        print_menu()
        choice = input("Select an option (1-5): ").strip()

        if choice in ACTIONS:
            try:
                ACTIONS[choice](conn)
            except Exception as e:
                print(f"  Unexpected error: {e}")
        elif choice == "5":
            print("Exiting. Goodbye!")
            break
        else:
            print("  Invalid option. Please enter a number from 1 to 5.")

    conn.close()


if __name__ == "__main__":
    main()
