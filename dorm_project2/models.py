#Макаревич Никонов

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
#Макаревич Никонов
@dataclass
class Пользователь:
    логин: str
    пароль: str
    фио: str
    email: str
    телефон: str
    роль: str = "Пользователь"