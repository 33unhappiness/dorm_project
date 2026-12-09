#Макаревич Никонов
import sqlite3
import os
from utils import hash_password

DB_PATH = os.path.join(os.path.dirname(__file__), "dorm.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Пользователи (
                логин TEXT PRIMARY KEY,
                пароль_hash TEXT NOT NULL,
                фио TEXT NOT NULL,
                email TEXT NOT NULL,
                телефон TEXT NOT NULL,
                роль TEXT NOT NULL DEFAULT 'Пользователь'
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Заявки (
                номер_заявки INTEGER PRIMARY KEY AUTOINCREMENT,
                номер_студента INTEGER NOT NULL,
                дата_подачи TEXT NOT NULL,
                желаемый_срок TEXT NOT NULL,
                статус TEXT NOT NULL DEFAULT 'Новая',
                номер_комнаты TEXT,
                телефон TEXT,
                email TEXT
            )
        """)

        cursor.execute("SELECT COUNT(*) FROM Пользователи")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO Пользователи (логин, пароль_hash, фио, email, телефон, роль)
                VALUES ('admin', ?, 'Администратор', 'admin@college.ru', '79991112233', 'Администратор')
            """, (hash_password('admin123'),))

            cursor.execute("""
                INSERT INTO Пользователи (логин, пароль_hash, фио, email, телефон, роль)
                VALUES ('user', ?, 'Иванов Иван', 'user@college.ru', '79992223344', 'Пользователь')
            """, (hash_password('user1234'),))

        cursor.execute("SELECT COUNT(*) FROM Заявки")
        if cursor.fetchone()[0] == 0:
            тестовые_заявки = [
                (101, '2025-05-01', '2025-09-01', 'Одобрена', 'A-101', '79991112233', 'ivanov@college.ru'),
                (102, '2025-05-02', '2025-09-01', 'На рассмотрении', None, '79992223344', 'petrov@college.ru'),
                (103, '2025-05-03', '2025-09-01', 'Новая', 'B-205', '79993334455', 'sidorova@college.ru')
            ]
            cursor.executemany("""
                INSERT INTO Заявки (номер_студента, дата_подачи, желаемый_срок, статус, номер_комнаты, телефон, email)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, тестовые_заявки)

        conn.commit()