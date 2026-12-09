#Макаревич Никонов
import logging
from database import init_db
from auth import LoginWindow
logging.basicConfig(
    filename="dorm.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    encoding="utf-8",
)
logger = logging.getLogger("dorm")
def main() -> None:
    init_db()
    app = LoginWindow()
    app.mainloop()

if __name__ == "__main__":
    main()