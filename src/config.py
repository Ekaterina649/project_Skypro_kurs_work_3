import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT"),
    "client_encoding": "utf8",
}
COMPANIES = [
    {"id": 1740, "name": "Яндекс"},
    {"id": 3529, "name": "Сбер"},
    {"id": 4181, "name": "ВКонтакте"},
    {"id": 3776, "name": "МТС"},
    {"id": 39305, "name": "Газпром"},
    {"id": 64174, "name": "2ГИС"},
    {"id": 1057, "name": "Ростех"},
    {"id": 907345, "name": "Ozon"},
    {"id": 4934, "name": "Билайн"},
    {"id": 2748, "name": "Лаборатория Касперского"},
]

