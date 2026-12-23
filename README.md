# BookNest Library System

A small library system for students and staff, built across four parts:
SQL (Part A), Python OOP (Part B), DSA (Part C) and Python with a database (Part D).

## Requirements

- Python 3 (tested on Python 3.14)
- Git
- Optional: DB Browser for SQLite, for viewing the database and running `queries.sql`

No third-party packages are needed. Everything comes from the Python standard library.

## 1. Get the code

```bash
git clone https://github.com/krnikitha2310/booknest.git
cd booknest
```

## 2. Create and activate a virtual environment

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks the activation script, run this once in the same window, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

**Windows (Command Prompt)**

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

When the venv is active, your prompt starts with `(.venv)`.

## 3. Install from requirements.txt

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 4. Run each file

### Part A: `schema.sql` and `queries.sql`

Build the SQLite database `booknest.db` from `schema.sql`:

```bash
python -c "import sqlite3; c = sqlite3.connect('booknest.db'); c.executescript(open('schema.sql', encoding='utf-8').read()); c.close()"
```

Then open `booknest.db` in DB Browser for SQLite and run the queries in `queries.sql`.
Each query is labelled with its question number (A4–A9).

`booknest.db` is a generated file. Git ignores it, so rebuild it with the command above.

### Part B: `booknest.py`

```bash
python booknest.py
```

### Part C: `dsa_tools.py`

```bash
python dsa_tools.py
```

The test block prints the result of every function, grouped by question (C1–C7).

### Part D: `db_layer.py`

```bash
python db_layer.py
```

Each run rebuilds `booknest.db` from `schema.sql` first, then runs the D1–D4 demos.

## 5. Deactivate the venv

```bash
deactivate
```

## Files

| File | Purpose |
|---|---|
| `README.md` | Setup and run instructions (this file) |
| `requirements.txt` | Dependencies (standard library only) |
| `schema.sql` | Part A: DDL and data |
| `queries.sql` | Part A: queries labelled by question number |
| `booknest.py` | Part B: OOP model |
| `dsa_tools.py` | Part C: DSA functions with a test block |
| `db_layer.py` | Part D: Python to database (sqlite3) |
| `answers.md` | Written answers, outputs, Big-O table |
| `er_diagram.svg` | ER diagram image (shown in `answers.md`) |
