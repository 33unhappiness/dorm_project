#Макаревич Никонов
from datetime import date
from models import Заявка, Пользователь
from utils import parse_date, validate_email, validate_phone_digits
import repository

def validate_request(data: dict) -> list[str]:
    errors = []
    try:
        student_id = int(data.get("номер_студента", ""))
        if student_id <= 0:
            raise ValueError
    except (TypeError, ValueError):
        errors.append("Номер студента: положительное целое число")

    if not parse_date(data.get("дата_подачи", "")):
        errors.append("Дата подачи: формат ГГГГ-ММ-ДД")

    desired = parse_date(data.get("желаемый_срок", ""))
    if desired is None:
        errors.append("Желаемый срок: дата в формате ГГГГ-ММ-ДД")
    elif desired < date.today():
        errors.append("Желаемый срок не может быть в прошлом")

    if not validate_email(data.get("email", "")):
        errors.append("Некорректный e-mail")

    if not validate_phone_digits(data.get("телефон", "")) or len(data.get("телефон", "")) != 11:
        errors.append("Телефон: 11 цифр")

    return errors

def create_request(data: dict) -> int:
    errors = validate_request(data)
    if errors:
        raise ValueError("\n".join(errors))

    заявка = Заявка(
        номер_студента=int(data["номер_студента"]),
        дата_подачи=parse_date(data["дата_подачи"]),
        желаемый_срок=parse_date(data["желаемый_срок"]),
        статус="Новая",
        номер_комнаты=(data.get("номер_комнаты") or None),
        телефон=data.get("телефон"),
        email=data.get("email")
    )
    return repository.insert_request(заявка)