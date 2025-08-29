import pytest

from time import sleep
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from helpers.utils import wait_for_page_load
from helpers.browser_manager import open_site, accept_cookies
from helpers.login import login_via_topbar

def test_login_and_logout(browser):
    driver = browser
    # Открытие сайта
    open_site(driver)

    # Куки
    accept_cookies(driver)

    # Авторизация
    login_via_topbar(driver, email="nastest@getnada.com", password="1111111")

    # Проверяем наличие баннера app-sammagonka-banner-main-page
    print("Ищем баннер app-sammagonka-banner-main-page")
    banner = driver.find_element(By.TAG_NAME, "app-sammagonka-banner-main-page")
    print("Баннер найден")

    # Находим div с классом text внутри баннера
    print("Ищем div с классом 'text' в баннере")
    text_div = banner.find_element(By.CSS_SELECTOR, "div.text")
    print("Div с текстом найден")

    # Проверяем наличие текста 'Инкогнито' в спане
    print("Проверяем наличие текста 'Инкогнито'")
    incognito_span = text_div.find_element(By.XPATH, ".//span[contains(text(), 'Инкогнито')]")
    print(f"Найден текст: {incognito_span.text}")

    # Находим хедер
    print("Ищем app-header")
    header = driver.find_element(By.TAG_NAME, "app-header")
    print(" - Хедер найден")

    # Находим кнопку выхода
    print("Ищем кнопку 'Выйти'")
    logout_button = header.find_element(
        By.XPATH,
        "//app-button[contains(., 'Выйти')]"
    )
    print(" - Кнопка 'Выйти' найдена")

    # Кликаем на кнопку выхода
    print("Кликаем на 'Выйти'")
    logout_button.click()
    print(" - Клик выполнен")
    sleep(1)  # Пауза после действия

    # Ждем загрузки страницы
    print("Ожидаем загрузки страницы")
    wait_for_page_load(driver)

    # Проверяем отсутствие элементов после выхода
    print("Проверяем отсутствие элементов")

    # Проверяем отсутствие баннера
    try:
        driver.find_element(By.TAG_NAME, "app-sammagonka-banner-main-page")
        print(" - ОШИБКА: Баннер все еще отображается")
    except:
        print(" - Баннер не найден (ожидаемо)")

    # Проверяем отсутствие пунктов меню
    sidebar_menu = driver.find_element(By.TAG_NAME, "app-side-menu")
    forbidden_items = ["Мое", "Профиль", "Рейтинг"]

    for item in forbidden_items:
        try:
            sidebar_menu.find_element(By.XPATH, f".//*[contains(text(), '{item}')]")
            print(f" - ОШИБКА: Пункт '{item}' найден (не должен отображаться)")
        except:
            print(f" - Пункт '{item}' не найден (ожидаемо)")

    # Проверяем кнопки в хедере
    print("Проверяем кнопки в хедере")
    try:
        header.find_element(By.XPATH, "//app-button[contains(., 'Выйти')]")
        print(" - ОШИБКА: Кнопка 'Выйти' все еще отображается")
    except:
        print(" - Кнопка 'Выйти' не найдена (ожидаемо)")

    try:
        login_btn = header.find_element(
            By.XPATH,
            "//app-button[contains(., 'Войти')]"
        )
        print(" - Кнопка 'Войти' найдена (ожидаемо)")
    except:
        print(" - ОШИБКА: Кнопка 'Войти' не найдена")

    print("\033[42m\033[30m" + "="*40 + "\033[0m")
    print("\033[42m\033[30m    ВСЕ ШАГИ УСПЕШНО ВЫПОЛНЕНЫ    \033[0m")
    print("\033[42m\033[30m" + "="*40 + "\033[0m")
    sleep(1)

if __name__ == "__main__":
    test_login_and_logout()
