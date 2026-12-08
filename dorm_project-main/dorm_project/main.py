#Макаревич Никонов

from database import init_db
from auth import LoginWindow

def main() -> None:
    init_db()
    app = LoginWindow()
    app.mainloop()

if __name__ == "__main__":
    main()