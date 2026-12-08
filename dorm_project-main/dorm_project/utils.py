#Макаревич Никонов
import re
import hashlib
from datetime import datetime
DATE_FMT = "%Y-%m-%d"
EMAIL_RE = re.compile(r"^[\w\.-]+@[\w\.-]+\.\w{2,}$")
PHONE_DIGITS_RE = re.compile(r"^\d{0,11}$")
def parse_date(value: str):
    try:
        return datetime.strptime(value.strip(), DATE_FMT).date()
    except (ValueError, AttributeError):
        return None
def validate_email(value: str) -> bool:
    return bool(EMAIL_RE.match(value or ""))
def validate_phone_digits(value: str) -> bool:
    return bool(PHONE_DIGITS_RE.match(value or ""))
def format_phone(digits: str) -> str:
    d = re.sub(r"\D", "", digits)
    if len(d) == 11:
        return f"+{d[0]}({d[1:4]}){d[4:7]}-{d[7:9]}-{d[9:11]}"
    return digits
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()