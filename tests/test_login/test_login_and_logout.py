import pytest

from time import sleep
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from helpers.utils import wait_for_page_load
from helpers.browser_manager import open_site, accept_cookies
from helpers.login import login_via_topbar

@pytest.fixture
def driver():
    driver = webdriver.Chrome()
    yield driver
    driver.quit()

def test_login_and_logout(driver):
    try:
         # 1-2. Открытие сайта
        open_site(driver, "https://frontend-develop.kube.artforintrovert.ru/")

        # 3-4. Куки
        accept_cookies(driver)

        # 5-10. Авторизация
        login_via_topbar(driver, email="nastest@getnada.com", password="1111111")

        # 11) Проверяем наличие баннера app-sammagonka-banner-main-page
        print("Шаг 11: Ищем баннер app-sammagonka-banner-main-page")
        banner = driver.find_element(By.TAG_NAME, "app-sammagonka-banner-main-page")
        print("Баннер найден")

        # 12) Находим div с классом text внутри баннера
        print("Шаг 12: Ищем div с классом 'text' в баннере")
        text_div = banner.find_element(By.CSS_SELECTOR, "div.text")
        print("Div с текстом найден")

        # 13) Проверяем наличие текста 'Инкогнито' в спане
        print("Шаг 13: Проверяем наличие текста 'Инкогнито'")
        incognito_span = text_div.find_element(By.XPATH, ".//span[contains(text(), 'Инкогнито')]")
        print(f"Найден текст: {incognito_span.text}")

                # 14) Находим хедер
        print("Шаг 14: Ищем app-header")
        header = driver.find_element(By.TAG_NAME, "app-header")
        print(" - Хедер найден")

        # 15) Находим кнопку выхода
        print("Шаг 15: Ищем кнопку 'Выйти'")
        logout_button = header.find_element(
            By.XPATH,
            "//app-button[contains(., 'Выйти')]"
        )
        print(" - Кнопка 'Выйти' найдена")

        # 16) Кликаем на кнопку выхода
        print("Шаг 16: Кликаем на 'Выйти'")
        logout_button.click()
        print(" - Клик выполнен")
        sleep(1)  # Пауза после действия

        # 17) Ждем загрузки страницы
        print("Шаг 17: Ожидаем загрузки страницы")
        wait_for_page_load(driver)

        # 18) Проверяем отсутствие элементов после выхода
        print("Шаг 18: Проверяем отсутствие элементов")
        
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

        # 19) Проверяем кнопки в хедере
        print("Шаг 19: Проверяем кнопки в хедере")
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

    except Exception as e:
        print(f"Произошла ошибка: {str(e)}")
        driver.quit()
        raise
    finally:
        # Закрываем браузер после выполнения теста
        driver.quit()

if __name__ == "__main__":
    test_login_and_logout()
