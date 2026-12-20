from flask import Flask, jsonify, request, render_template
import os
import sqlite3

app = Flask(__name__)
DATABASE_DIR = "/tmp" if os.getenv("VERCEL") else os.getcwd()
os.makedirs(DATABASE_DIR, exist_ok=True)
DATABASE = os.path.join(DATABASE_DIR, "students.db")


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_number TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            department TEXT NOT NULL,
            mark1 REAL NOT NULL,
            mark2 REAL NOT NULL,
            mark3 REAL NOT NULL,
            mark4 REAL NOT NULL,
            mark5 REAL NOT NULL,
            attendance REAL NOT NULL,
            total REAL NOT NULL,
            average REAL NOT NULL
        )
    """)
    connection.commit()
    connection.close()


def calculate(values):
    marks = [float(values[f"mark{i}"]) for i in range(1, 6)]
    if any(mark < 0 or mark > 100 for mark in marks):
        raise ValueError("Each mark must be between 0 and 100")
    total = sum(marks)
    average = round(total / 5, 2)
    attendance = float(values["attendance"])
    if attendance < 0 or attendance > 100:
        raise ValueError("Attendance must be between 0 and 100")
    return total, average, attendance


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/api/students", methods=["GET"])
def get_students():
    connection = get_db()
    rows = connection.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    connection.close()
    return jsonify([dict(row) for row in rows])


@app.route("/api/students", methods=["POST"])
def create_student():
    values = request.get_json(silent=True) or {}
    required = ["name", "rollNumber", "email", "phone", "department", "mark1", "mark2", "mark3", "mark4", "mark5", "attendance"]
    if any(not str(values.get(field, "")).strip() for field in required):
        return jsonify({"error": "Please fill every field"}), 400
    try:
        total, average, attendance = calculate(values)
        connection = get_db()
        connection.execute("""
            INSERT INTO students
            (name, roll_number, email, phone, department, mark1, mark2, mark3, mark4, mark5, attendance, total, average)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            values["name"].strip(), values["rollNumber"].strip(), values["email"].strip(),
            values["phone"].strip(), values["department"], *(float(values[f"mark{i}"]) for i in range(1, 6)),
            attendance, total, average
        ))
        connection.commit()
        connection.close()
    except sqlite3.IntegrityError:
        return jsonify({"error": "This roll number already exists"}), 409
    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400
    return jsonify({"message": "Student registered successfully"}), 201


@app.route("/api/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    values = request.get_json(silent=True) or {}
    required = ["name", "rollNumber", "email", "phone", "department", "mark1", "mark2", "mark3", "mark4", "mark5", "attendance"]
    if any(not str(values.get(field, "")).strip() for field in required):
        return jsonify({"error": "Please fill every field"}), 400
    try:
        total, average, attendance = calculate(values)
        connection = get_db()
        cursor = connection.execute("""
            UPDATE students SET name=?, roll_number=?, email=?, phone=?, department=?,
            mark1=?, mark2=?, mark3=?, mark4=?, mark5=?, attendance=?, total=?, average=?
            WHERE id=?
        """, (
            values["name"].strip(), values["rollNumber"].strip(), values["email"].strip(),
            values["phone"].strip(), values["department"], *(float(values[f"mark{i}"]) for i in range(1, 6)),
            attendance, total, average, student_id
        ))
        connection.commit()
        connection.close()
        if cursor.rowcount == 0:
            return jsonify({"error": "Student not found"}), 404
    except sqlite3.IntegrityError:
        return jsonify({"error": "This roll number already exists"}), 409
    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400
    return jsonify({"message": "Student updated successfully"})


@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    connection = get_db()
    cursor = connection.execute("DELETE FROM students WHERE id=?", (student_id,))
    connection.commit()
    connection.close()
    if cursor.rowcount == 0:
        return jsonify({"error": "Student not found"}), 404
    return jsonify({"message": "Student deleted successfully"})


init_db()

if __name__ == "__main__":
    app.run(debug=True)
