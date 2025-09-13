"""
Database initialization and management for BioAttend system
"""

import sqlite3
import os
from datetime import datetime


def init_database():
    """Initialize the SQLite database with required tables"""
    
    # Create database connection
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    
    # Create students table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_no TEXT UNIQUE NOT NULL,
            iris_template TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create attendance table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            date DATE NOT NULL,
            status TEXT NOT NULL DEFAULT 'Present',
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students (id),
            UNIQUE(student_id, date)
        )
    ''')
    
    # Commit changes and close connection
    conn.commit()
    conn.close()
    
    print("Database initialized successfully!")


def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect('attendance.db')
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn


def add_student(name, roll_no, iris_template):
    """Add a new student to the database"""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO students (name, roll_no, iris_template) VALUES (?, ?, ?)',
            (name, roll_no, iris_template)
        )
        student_id = cursor.lastrowid
        conn.commit()
        return student_id
    except sqlite3.IntegrityError:
        return None  # Student with this roll number already exists
    finally:
        conn.close()


def get_student_by_roll_no(roll_no):
    """Get student by roll number"""
    conn = get_db_connection()
    student = conn.execute(
        'SELECT * FROM students WHERE roll_no = ?', (roll_no,)
    ).fetchone()
    conn.close()
    return student


def get_student_by_iris_template(iris_template):
    """Get student by iris template hash"""
    conn = get_db_connection()
    student = conn.execute(
        'SELECT * FROM students WHERE iris_template = ?', (iris_template,)
    ).fetchone()
    conn.close()
    return student


def mark_attendance(student_id, date=None):
    """Mark attendance for a student"""
    if date is None:
        date = datetime.now().strftime('%Y-%m-%d')
    
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO attendance (student_id, date) VALUES (?, ?)',
            (student_id, date)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # Attendance already marked for today
    finally:
        conn.close()


def get_attendance_by_date(date):
    """Get attendance records for a specific date"""
    conn = get_db_connection()
    records = conn.execute('''
        SELECT s.name, s.roll_no, a.status, a.timestamp
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        WHERE a.date = ?
        ORDER BY s.roll_no
    ''', (date,)).fetchall()
    conn.close()
    return records


def get_student_attendance_history(student_id, limit=30):
    """Get attendance history for a specific student"""
    conn = get_db_connection()
    records = conn.execute('''
        SELECT date, status, timestamp
        FROM attendance
        WHERE student_id = ?
        ORDER BY date DESC
        LIMIT ?
    ''', (student_id, limit)).fetchall()
    conn.close()
    return records


def get_all_students():
    """Get all registered students"""
    conn = get_db_connection()
    students = conn.execute(
        'SELECT id, name, roll_no, created_at FROM students ORDER BY roll_no'
    ).fetchall()
    conn.close()
    return students


if __name__ == '__main__':
    init_database()