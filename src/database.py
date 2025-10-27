import psycopg2

from src.config import DB_CONFIG


class DatabaseManager:
    """Класс для управления базой данных."""

    def __init__(self, config: dict) -> None:
        """Инициализация менеджера базы данных."""
        self.config = config

    def create_db(self) -> None:
        """Создание базы данных."""
        try:
            conn = psycopg2.connect(
                host=self.config["host"],
                database="postgres",
                user=self.config["user"],
                password=self.config["password"],
                port=self.config["port"],
            )
            conn.autocommit = True
            cursor = conn.cursor()

            cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s", (self.config["dbname"],))
            exists = cursor.fetchone()

            if not exists:
                cursor.execute(f"CREATE DATABASE {self.config['dbname']}")
                print(f"База данных {self.config['dbname']} создана успешно")
            else:
                print(f"База данных {self.config['dbname']} уже существует")

            cursor.close()
            conn.close()

        except Exception as e:
            print(f"Ошибка при создании базы данных: {e}")

    def create_tables(self) -> None:
        """Создание таблиц в базе данных."""
        try:
            with psycopg2.connect(**self.config) as conn:
                with conn.cursor() as cur:
                    # Таблица employers
                    cur.execute(
                        """
                        CREATE TABLE IF NOT EXISTS employers (
                            employer_id INTEGER PRIMARY KEY,
                            name VARCHAR(200) NOT NULL,
                            url VARCHAR(200),
                            description TEXT
                        )
                    """
                    )

                    # Таблица vacancies
                    cur.execute(
                        """
                        CREATE TABLE IF NOT EXISTS vacancies (
                            vacancy_id INTEGER PRIMARY KEY,
                            employer_id INTEGER REFERENCES employers(employer_id),
                            title VARCHAR(255) NOT NULL,
                            salary_from INTEGER,
                            salary_to INTEGER,
                            currency VARCHAR(10),
                            url VARCHAR(255),
                            requirement TEXT,
                            experience VARCHAR(100),
                            employment VARCHAR(100)
                        )
                    """
                    )

            print("Таблицы созданы успешно")

        except Exception as e:
            print(f"Ошибка при создании таблиц: {e}")


def setup_database() -> DatabaseManager:
    """
    Настройка базы данных - создание БД и таблиц.

    Returns:
        DatabaseManager: Объект для управления БД
    """
    db_manager = DatabaseManager(DB_CONFIG)
    db_manager.create_db()
    db_manager.create_tables()
    return db_manager
