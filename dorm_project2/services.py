#Макаревич Никонов
import logging
from datetime import date
from models import Заявка, Пользователь
from utils import parse_date, validate_email, validate_phone_digits, hash_password
from exceptions import ValidationError
import repository

logger = logging.getLogger("dorm.services")


def validate_request(data: dict) -> list[str]:
    errors = []
    try:
        student_id = int(data.get("номер_студента", ""))
        if student_id <= 0:
            raise ValueError
    except (TypeError, ValueError):
        logger.warning("Некорректный номер студента: %r", data.get("номер_студента"))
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
    if len(data.get("телефон", "")) != 11 or not validate_phone_digits(data.get("телефон", "")):
        errors.append("Телефон: 11 цифр")
    return errors


def create_request(data: dict) -> int:
    errors = validate_request(data)
    if errors:
        raise ValidationError(errors)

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


def validate_registration(data: dict) -> list[str]:
    errors = []
    if len(data.get("фио", "").split()) < 2:
        errors.append("Введите полное ФИО (2+ слова)")
    if not validate_email(data.get("email", "")):
        errors.append("Некорректный e-mail")
    if len(data.get("телефон", "")) != 11:
        errors.append("Телефон: 11 цифр")
    if len(data.get("логин", "")) < 4:
        errors.append("Логин: минимум 4 символа")
    if len(data.get("пароль", "")) < 8:
        errors.append("Пароль ≥ 8 символов")
    if repository.get_user_by_login(data.get("логин", "")):
        errors.append("Пользователь с таким логином уже существует")
    return errors


def register_user(data: dict) -> bool:
    errors = validate_registration(data)
    if errors:
        raise ValidationError(errors)
    user = Пользователь(
        логин=data["логин"],
        пароль=data["пароль"],
        фио=data["фио"],
        email=data["email"],
        телефон=data["телефон"],
        роль=data.get("роль", "Пользователь")
    )
    return repository.add_user(user)


def change_password(login: str, old_password: str, new_password: str) -> list[str]:
    errors = []
    user = repository.get_user_by_login(login)
    if not user:
        errors.append("Пользователь не найден")
    elif user.пароль != hash_password(old_password):
        errors.append("Неверный старый пароль")
    if len(new_password) < 8:
        errors.append("Новый пароль должен быть не менее 8 символов")

    if not errors:
        repository.update_user_password(login, hash_password(new_password))
        logger.info("Пароль изменён для %s", login)
    return errors


def calc_occupancy(занято: int, всего: int) -> float:
    try:
        return round(100.0 * занято / всего, 1)
    except ZeroDivisionError:
        logger.warning("Деление на ноль: всего=%d, занято=%d", всего, занято)
        return 0.0