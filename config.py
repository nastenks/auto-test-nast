import os
from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()

class Config:
    BASE_URL = os.getenv('BASE_URL')
    