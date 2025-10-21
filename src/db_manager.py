from typing import Dict, List

import psycopg2


class DBManager:
    """Класс для управления данными в базе данных"""

    def __init__(self, config: dict):
        self.config = config

    def get_connection(self):
        """Получение соединения с базой данных"""
        return psycopg2.connect(**self.config)

    def insert_employer_data(self, employers_data: Dict) -> None:
        """Вставка данных работодателей и вакансий в БД"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            for employer_id, employer_data in employers_data.items():
                employer = employer_data["employer"]

                # Вставка работодателя
                cursor.execute(
                    """
                    INSERT INTO employers (employer_id, name, url, description)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (employer_id) DO UPDATE SET
                        name = EXCLUDED.name,
                        url = EXCLUDED.url,
                        description = EXCLUDED.description
                    """,
                    (
                        employer_id,
                        employer.get("name"),
                        employer.get("alternate_url", ""),
                        employer.get("description", "")[:500],
                    ),
                )

                # Вставка вакансий
                for vacancy in employer_data["vacancies"]:
                    salary_from = None
                    salary_to = None
                    currency = None

                    if vacancy.get("salary"):
                        salary_from = vacancy.get("salary", {}).get("from")
                        salary_to = vacancy.get("salary", {}).get("to")
                        currency = vacancy.get("salary", {}).get("currency")

                    # Очистка текста от не-UTF8 символов
                    title = vacancy.get("name", "")
                    if title:
                        title = title.encode("utf-8", "ignore").decode("utf-8")

                    # Получаем requirement из snippet
                    requirement = vacancy.get("snippet", {}).get("requirement", "")
                    if requirement:
                        requirement = requirement.encode("utf-8", "ignore").decode("utf-8")

                    # Получаем URL вакансии
                    url_vacancy = vacancy.get("alternate_url", "")

                    cursor.execute(
                        """
                        INSERT INTO vacancies (vacancy_id, employer_id, title, salary_from,
                                              salary_to, currency, url, requirement, experience, employment)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (vacancy_id) DO UPDATE SET
                            title = EXCLUDED.title,
                            salary_from = EXCLUDED.salary_from,
                            salary_to = EXCLUDED.salary_to,
                            currency = EXCLUDED.currency,
                            url = EXCLUDED.url,
                            requirement = EXCLUDED.requirement,
                            experience = EXCLUDED.experience,
                            employment = EXCLUDED.employment
                        """,
                        (
                            vacancy["id"],
                            employer_id,
                            title,
                            salary_from,
                            salary_to,
                            currency,
                            url_vacancy,
                            requirement,
                            vacancy.get("experience", {}).get("name", ""),
                            vacancy.get("employment", {}).get("name", ""),
                        ),
                    )

                conn.commit()
                print(f"Данные для {employer.get('name')} успешно загружены")

        except Exception as e:
            conn.rollback()
            print(f"Ошибка при вставке данных: {e}")
            import traceback

            traceback.print_exc()

        finally:
            cursor.close()
            conn.close()

    def get_companies_and_vacancies_count(self) -> List[tuple]:
        """
        Получение списка всех компаний и количества вакансий у каждой компании
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """SELECT employers.name, COUNT(vacancies.vacancy_id)
                FROM employers
                LEFT JOIN vacancies USING (employer_id)
                GROUP BY employers.employer_id, employers.name"""
            )

            return cursor.fetchall()
        except Exception as e:
            print(f"Ошибка при получении данных: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    def get_all_vacancies(self) -> List[tuple]:
        """
        Получение списка всех вакансий с указанием названия компании,
        названия вакансии, зарплаты и ссылки на вакансию
        """

        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """SELECT vacancies.title,vacancies.salary_from, vacancies.salary_to, vacancies.url, employers.name
                            FROM vacancies
                            LEFT JOIN employers USING (employer_id)"""
            )

            return cursor.fetchall()
        except Exception as e:
            print(f"Ошибка при получении данных: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    def get_avg_salary(self) -> float:
        """
        Получение средней зарплаты по вакансиям
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                       SELECT AVG((COALESCE(salary_from, 0) + COALESCE(salary_to, 0)) / 2) as avg_salary
                       FROM vacancies
                       WHERE salary_from IS NOT NULL OR salary_to IS NOT NULL
                   """
            )

            result = cursor.fetchone()
            return round(result[0], 2) if result and result[0] else 0.0

        except Exception as e:
            print(f"Ошибка при получении данных: {e}")
            return 0.0
        finally:
            cursor.close()
            conn.close()

    def get_vacancies_with_higher_salary(self) -> List[tuple]:
        """
        Получение списка всех вакансий, у которых зарплата выше средней по всем вакансиям
        """

        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                             SELECT vacancies.title,vacancies.salary_from, vacancies.salary_to, vacancies.url, employers.name
                                FROM vacancies
                                LEFT JOIN employers USING (employer_id)
                                WHERE (salary_from + salary_to) / 2 > (
                                SELECT AVG((salary_from + salary_to) / 2)
                                FROM vacancies 
                                WHERE salary_from IS NOT NULL AND salary_to IS NOT NULL
                                )AND salary_from IS NOT NULL AND salary_to IS NOT NULL
                           """
            )

            return cursor.fetchall()

        except Exception as e:
            print(f"Ошибка при получении данных: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    def get_vacancies_with_keyword(self, keyword: str) -> List[tuple]:
        """
        Получение списка всех вакансий, в названии которых содержатся переданные слова
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """SELECT vacancies.*, employers.name as company_name 
                   FROM vacancies
                   JOIN employers ON vacancies.employer_id = employers.employer_id
                   WHERE LOWER(vacancies.title) LIKE LOWER(%s)
                   OR LOWER(vacancies.requirement) LIKE LOWER(%s)
                """,
                (f"%{keyword}%", f"%{keyword}%"),
            )

            return cursor.fetchall()  # ← ВОТ ИСПРАВЛЕНИЕ!

        except Exception as e:
            print(f"Ошибка при получении данных: {e}")
            return []
        finally:
            cursor.close()
            conn.close()
