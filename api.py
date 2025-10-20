from typing import Optional, Dict, List

import requests

from config import COMPANIES_2


class APIHH:
    """Модуль для взаимодействия с API hh.ru"""

    def __init__(self):
        self.base_url = "https://api.hh.ru/"

    def get_employer_info(self, employer_id: int) -> Optional[Dict]:
        """Получение информации о работодателе"""
        try:

            url = f"{self.base_url}employers/{employer_id}"
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Ошибка при получении данных работодателя {employer_id}: {e}")
            return None

    def get_employer_vacancies(self, employer_id: int) -> List[Dict]:
        """Получение вакансий работодателя"""
        vacancies = []
        page = 0
        per_page = 100

        try:
            while True:
                url = f"{self.base_url}vacancies"
                params = {
                    'employer_id': employer_id,
                    'page': page,
                    'per_page': per_page
                }
                response = requests.get( url,params=params)
                response.raise_for_status()
                data = response.json()

                items = data.get('items', [])
                for item in items:
                    vacancies.append(item)

                if page >= data.get('pages', 1) - 1:
                    break
                page += 1
        except requests.RequestException as e:
            print(f"Ошибка при получении вакансий работодателя {employer_id}: {e}")
        return vacancies

    def get_all_employers_data(self, companies: List[Dict]) -> Dict:
        """
        Получение данных всех работодателей и их вакансий"""

        employers_data = {}

        for company in companies:
            print(f"Получение данных для {company['name']}...")

            employer_info = self.get_employer_info(company['id'])
            if employer_info:
                vacancies = self.get_employer_vacancies(company['id'])

                employers_data[company['id']] = {
                    'employer': employer_info,
                    'vacancies': vacancies
                }

                print(f"Получено {len(vacancies)} вакансий для {company['name']}")

        return employers_data


data_1 = APIHH()
employers_data = data_1.get_all_employers_data(COMPANIES_2)
print(employers_data)