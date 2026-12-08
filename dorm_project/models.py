#Макаревич Никонов
"""
models.py — структуры данных (классы сущностей).
"""
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

@dataclass
class Заявка:
    номер_заявки: Optional[int] = None
    номер_студента: int = 0
    дата_подачи: date = field(default_factory=date.today)
    желаемый_срок: date = field(default_factory=date.today)
    статус: str = "Новая"
    номер_комнаты: Optional[str] = None
    телефон: Optional[str] = None
    email: Optional[str] = None

    СТАТУСЫ = ("Новая", "На рассмотрении", "Одобрена",
               "Отклонена", "Забронирована", "Закрыта", "Отменена")

    def to_dict(self) -> dict:
        return {
            "номер_заявки": self.номер_заявки,
            "номер_студента": self.номер_студента,
            "дата_подачи": str(self.дата_подачи),
            "желаемый_срок": str(self.желаемый_срок),
            "статус": self.статус,
            "номер_комнаты": self.номер_комнаты,
            "телефон": self.телефон,
            "email": self.email,
        }
@dataclass
class Пользователь:
    логин: str
    пароль: str
    фио: str
    email: str
    телефон: str
    роль: str = "Студент"