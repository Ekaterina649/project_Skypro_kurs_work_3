from src.api import HHAPI
from src.config import COMPANIES, DB_CONFIG
from src.database import setup_database
from src.db_manager import DBManager
from src.user_interface import user_interface


def main():
    """Основная функция приложения"""
    print("Работа с вакансиями hh.ru")

    print("1. Настройка базы данных")
    setup_database()

    print("2. Получение данных с hh.ru")
    data = HHAPI()
    employers_data = data.get_all_employers_data(COMPANIES)

    print("3. Загрузка данных в БД")
    db_manager = DBManager(DB_CONFIG)
    db_manager.insert_employer_data(employers_data)

    user_interface(db_manager)


if __name__ == "__main__":
    main()
