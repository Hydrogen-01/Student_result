from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("result.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject_name TEXT,
            marks_obtained REAL,
            total_marks REAL,
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    """)

    conn.commit()
    conn.close()

init_db()


@app.route("/", methods=["GET", "POST"])
def home():
    conn = sqlite3.connect("result.db")
    cursor = conn.cursor()

    if request.method == "POST":
        name = request.form["name"]
        subject = request.form["subject"]
        marks_obtained = float(request.form["marks_obtained"])
        total_marks = float(request.form["total_marks"])

        # Check if student exists
        cursor.execute("SELECT id FROM students WHERE name = ?", (name,))
        student = cursor.fetchone()

        if student:
            student_id = student[0]
        else:
            cursor.execute("INSERT INTO students (name) VALUES (?)", (name,))
            student_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO subjects (student_id, subject_name, marks_obtained, total_marks)
            VALUES (?, ?, ?, ?)
        """, (student_id, subject, marks_obtained, total_marks))

        conn.commit()
        return redirect("/")

    # Fetch students
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    results = []

    for student in students:
        student_id = student[0]
        name = student[1]

        cursor.execute("SELECT * FROM subjects WHERE student_id = ?", (student_id,))
        subjects = cursor.fetchall()

        total_obtained = sum(sub[3] for sub in subjects)
        total_max = sum(sub[4] for sub in subjects)

        percentage = round((total_obtained / total_max) * 100, 2) if total_max > 0 else 0

        results.append({
            "name": name,
            "subjects": subjects,
            "total_obtained": total_obtained,
            "total_max": total_max,
            "percentage": percentage
        })

    conn.close()

    return render_template("index.html", results=results)


@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("result.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM subjects WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
