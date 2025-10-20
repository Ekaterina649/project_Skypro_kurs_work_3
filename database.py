import psycopg2
from config import DB_CONFIG

class DatabaseManager:
    """Класс для управления базой данных"""


    def __init__(self, config: dict):
        """
        Инициализация менеджера базы данных
        """
        self.config = config

    def create_db(self) -> None:
        try:
            conn = psycopg2.connect(
                host=self.config['host'],
                database=self.config['dbname'],
                user=self.config['user'],
                password=self.config['152315'],
                port=self.config['port'],
            )

            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s",
                           (self.config['dbname'],))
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

    def create_tables(self):
        """Создание таблиц в базе данных"""
        try:
            with psycopg2.connect(**self.config) as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        CREATE TABLE IF NOT EXISTS employers(
                            employer_id INTEGER PRIMARY KEY,
                            name VARCHAR(200) NOT NULL,
                            url VARCHAR(200),
                            description TEXT
                        )
                    """)

                    cur.execute("""
                        CREATE TABLE IF NOT EXISTS vacancies(
                            vacancy_id INTEGER PRIMARY KEY,
                            employer_id INTEGER REFERENCES employers(employer_id),
                            title VARCHAR(200) NOT NULL,
                            salary_from INTEGER,
                            salary_to INTEGER,
                            url_vacancies VARCHAR(200),
                            currency VARCHAR(10),
                            experience VARCHAR(100),
                            requirement TEXT
                        )
                    """)

            print("Таблицы созданы успешно")

        except Exception as e:
            print(f"Ошибка при создании таблиц: {e}")


def setup_database() -> DatabaseManager:
    """
    Настройка базы данных - создание БД и таблиц
    """
    db_manager = DatabaseManager(DB_CONFIG)
    db_manager.create_db()
    db_manager.create_tables()
    return db_manager