from src.db_manager import DBManager


def user_interface(db_manager: DBManager) -> None:
    while True:
        print("Выберите действие: ")
        print(
            "1. Получить список всех компаний и количества вакансий у каждой компании\n"
            "2. Получить список всех вакансий\n"
            "3. Получить среднюю зарплату по вакансиям\n"
            "4. Получить список всех вакансий, у которых зарплата выше средней по всем вакансиям\n"
            "5. Поиск вакансий по ключевому слову\n"
            "6. Выход\n"
        )

        choice = input("Введите номер действия: ")
        if choice == "1":
            print("\n Список всех компаний и их вакансий ")
            data = db_manager.get_companies_and_vacancies_count()

            if not data:
                print("Нет данных для отображения")
                return

            for company, count in data:
                ending = get_vacancy_ending(count)
                print(f"{company}: {count} {ending}")

        elif choice == "2":
            print("Список всех вакансий")
            print("\n--- Все вакансии ---")
            data = db_manager.get_all_vacancies()

            if not data:
                print("Нет данных для отображения")
                return

            for title, salary_from, salary_to, url, name in data:
                if salary_to is None or salary_from is None:
                    salary_from = "-"
                    salary_to = "-"
                    print(f"Компания: {name}")
                    print(f"Вакансия: {title}")
                    print(f"Зарплата от: {salary_from}")
                    print(f"Зарплата до: {salary_to}")
                    print(f"Ссылка: {url}")
                    print("-" * 40)
        elif choice == "3":
            print("Cредняя зарплат по вакансиям")

            avg_salary = db_manager.get_avg_salary()
            print(f"Средняя зарплата по всем вакансиям: {avg_salary} руб.")

        elif choice == "4":

            print("Вакансии, у которых зарплата выше средней по всем вакансиям")
            data = db_manager.get_vacancies_with_higher_salary()

            if not data:
                print("Нет данных для отображения")
                continue
            for title, salary_from, salary_to, url, company in data:
                salary_str = (
                    f"{salary_from} - {salary_to}"
                    if salary_from and salary_to
                    else str(salary_from or salary_to or "не указана")
                )
                print(f"Компания: {company}")
                print(f"Вакансия: {title}")
                print(f"Зарплата: {salary_str}")
                print(f"Ссылка: {url}")

                print("-" * 40)

        elif choice == "5":

            keyword = input("\nВведите ключевое слово для поиска: ").strip()

            if not keyword:
                print("Ключевое слово не может быть пустым")

                continue

            print(f"\n--- Результаты поиска по слову '{keyword}' ---")

            data = db_manager.get_vacancies_with_keyword(keyword)

            if not data:
                print("Вакансии по вашему запросу не найдены")

                continue

            # Исправленная распаковка - используем индексы

            for vacancy in data:
                title = vacancy[2]
                company = vacancy[10]  # company_name из запроса
                salary_from = vacancy[3]
                salary_to = vacancy[4]
                url = vacancy[6]
                salary_str = (
                    f"{salary_from} - {salary_to}"
                    if salary_from and salary_to
                    else str(salary_from or salary_to or "не указана")
                )
                print(f"Компания: {company}")
                print(f"Вакансия: {title}")
                print(f"Зарплата: {salary_str}")
                print(f"Ссылка: {url}")
                print("-" * 40)

        elif choice == "6":
            print("Вы вышли из программы")
            break
        else:
            print("Неверный выбор. Попробуйте еще раз.")
            continue

def get_vacancy_ending(count: int) -> str:
    """
    Функция для подбора правильного окончания слова 'вакансия'
    в зависимости от числа
    """
    if count % 10 == 1 and count % 100 != 11:
        return "вакансия"
    elif count % 10 in [2, 3, 4] and count % 100 not in [12, 13, 14]:
        return "вакансии"
    else:
        return "вакансий"