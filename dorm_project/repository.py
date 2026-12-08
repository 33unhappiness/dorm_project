#Макаревич Никонов
from datetime import datetime
from database import get_connection
from models import Заявка, Пользователь
from utils import parse_date
def get_all_requests() -> list[Заявка]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Заявки ORDER BY номер_заявки")
        rows = cursor.fetchall()

        result = []
        for row in rows:
            result.append(Заявка(
                номер_заявки=row["номер_заявки"],
                номер_студента=row["номер_студента"],
                дата_подачи=parse_date(row["дата_подачи"]),
                желаемый_срок=parse_date(row["желаемый_срок"]),
                статус=row["статус"],
                номер_комнаты=row["номер_комнаты"],
                телефон=row["телефон"],
                email=row["email"]
            ))
        return result


def get_request_by_id(request_id: int):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Заявки WHERE номер_заявки = ?", (request_id,))
        row = cursor.fetchone()
        if row:
            return Заявка(
                номер_заявки=row["номер_заявки"],
                номер_студента=row["номер_студента"],
                дата_подачи=parse_date(row["дата_подачи"]),
                желаемый_срок=parse_date(row["желаемый_срок"]),
                статус=row["статус"],
                номер_комнаты=row["номер_комнаты"],
                телефон=row["телефон"],
                email=row["email"]
            )
        return None


def insert_request(заявка: Заявка) -> int:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Заявки (номер_студента, дата_подачи, желаемый_срок, статус, номер_комнаты, телефон, email)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            заявка.номер_студента,
            str(заявка.дата_подачи),
            str(заявка.желаемый_срок),
            заявка.статус,
            заявка.номер_комнаты,
            заявка.телефон,
            заявка.email
        ))
        conn.commit()
        return cursor.lastrowid


def update_request_field(request_id: int, field: str, value) -> bool:
    allowed = {"номер_студента", "желаемый_срок", "статус", "номер_комнаты"}
    if field not in allowed:
        raise ValueError(f"Поле «{field}» нельзя редактировать")

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(f"UPDATE Заявки SET {field} = ? WHERE номер_заявки = ?", (value, request_id))
        conn.commit()
        return cursor.rowcount > 0


def delete_request(request_id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Заявки WHERE номер_заявки = ?", (request_id,))
        conn.commit()
        return cursor.rowcount > 0


def add_user(user: Пользователь) -> bool:
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO Пользователи (логин, пароль, фио, email, телефон, роль)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (user.логин, user.пароль, user.фио, user.email, user.телефон, user.роль))
            conn.commit()
            return True
    except Exception:

        return False


def get_user_by_login(login: str):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Пользователи WHERE логин = ?", (login,))
        row = cursor.fetchone()
        if row:
            return Пользователь(
                логин=row["логин"],
                пароль=row["пароль"],
                фио=row["фио"],
                email=row["email"],
                телефон=row["телефон"],
                роль=row["роль"]
            )
        return None