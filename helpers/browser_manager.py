from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from time import sleep

from .utils import wait_for_page_load
from config import Config

def open_site(driver, path=""):
    """Открытие сайта и базовая настройка"""
    full_url = f"{Config.BASE_URL}{path}"
    print("Открываем сайт:", full_url)
    driver.get(full_url)
    driver.maximize_window()
    wait_for_page_load(driver)
    sleep(1)

    # Использование в тестах:
    # Просто открыть базовый URL
    # open_site(driver)
    # Или открыть конкретный путь
    # open_site(driver, "login")

def accept_cookies(driver):
    """Обработка куки-баннера"""
    print("Обрабатываем куки-баннер")
    cookie_banner = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.TAG_NAME, "app-cookie-consent"))
    )
    accept_button = cookie_banner.find_element(
        By.XPATH, ".//button[contains(@data-translate-id, 'COOKIE_CONSENT/BUTTON')]"
    )
    accept_button.click()
    WebDriverWait(driver, 10).until(
        EC.invisibility_of_element_located((By.TAG_NAME, "app-cookie-consent"))
    )
    print("Куки приняты")
    sleep(1)