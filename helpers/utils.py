from datetime import datetime
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from time import sleep

def wait_for_page_load(driver, timeout=10):
    """Ждём загрузки страницы"""
    print("Ожидаем загрузки страницы...")
    sleep(1)
    WebDriverWait(driver, timeout).until(
        lambda d: d.execute_script('return document.readyState') == 'complete'
    )
    print("Страница успешно загружена")

def generate_test_email():
    """Генерация уникального email"""
    now = datetime.now()
    return f"testautonas{now.strftime('%d_%b_%Y_%H.%M.%S').lower()}@getnada.com"