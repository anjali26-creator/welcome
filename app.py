
from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

DATABASE = "students.db"


# Create database table
def create_table():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# 1. Add a student
@app.route('/students', methods=['POST'])
def add_student():
    data = request.get_json()

    if not data or 'name' not in data:
        return jsonify({"error": "Name is required"}), 400

    name = data['name'].strip()

    if not name:
        return jsonify({"error": "Name cannot be empty"}), 400

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO students (name) VALUES (?)",
        (name,)
    )

    student_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Student added successfully",
        "id": student_id,
        "name": name
    }), 201


# 2. Get all students
@app.route('/students', methods=['GET'])
def get_students():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    conn.close()

    return jsonify([
        dict(student) for student in students
    ]), 200


# 3. Get student by ID
@app.route('/students/<int:id>', methods=['GET'])
def get_student(id):
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE id = ?",
        (id,)
    )

    student = cursor.fetchone()
    conn.close()

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    return jsonify(dict(student)), 200


# 4. Update student
@app.route('/students/<int:id>', methods=['PUT'])
def update_student(id):
    data = request.get_json()

    if not data or 'name' not in data:
        return jsonify({"error": "Name is required"}), 400

    name = data['name'].strip()

    if not name:
        return jsonify({"error": "Name cannot be empty"}), 400

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE students SET name = ? WHERE id = ?",
        (name, id)
    )

    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "Student not found"}), 404

    conn.close()

    return jsonify({
        "message": "Student updated successfully",
        "id": id,
        "name": name
    }), 200


# 5. Delete student
@app.route('/students/<int:id>', methods=['DELETE'])
def delete_student(id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id = ?",
        (id,)
    )

    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "Student not found"}), 404

    conn.close()

    return jsonify({
        "message": "Student deleted successfully"
    }), 200


# Main function
if __name__ == '__main__':
    create_table()
    app.run(debug=True)
