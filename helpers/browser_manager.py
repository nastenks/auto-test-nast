from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from .utils import wait_for_page_load
from time import sleep

def open_site(driver, url):
    """Открытие сайта и базовая настройка"""
    print("Открываем сайт:", url)
    driver.get(url)
    driver.maximize_window()
    wait_for_page_load(driver)
    sleep(1)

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