# Student Records Manager

Menu-driven CRUD application for managing student records in a local SQLite database.

## Run

No dependencies — uses Python's built-in `sqlite3` module.

```bash
python students.py
```

The database file `students.db` is created automatically on first run.

## Menu

| Option | Action |
|---|---|
| 1 | Add a new student (name, grade, email) |
| 2 | View all students |
| 3 | Update a student's name, grade, or email by ID |
| 4 | Delete a student by ID (requires confirmation) |
| 5 | Exit |

## Validation

- Name and grade cannot be empty
- Email must contain `@` and a valid domain
- ID inputs must be integers
- Delete requires explicit Y/N confirmation
- All errors caught with try-except — app never crashes on bad input

## Persistence

All changes are committed to `students.db` and survive between sessions.
