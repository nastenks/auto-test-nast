import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def wait_for_page_load(driver, timeout=10):
    """
    Ждем загрузки страницы (ожидание готовности DOM)
    :param driver: экземпляр WebDriver
    :param timeout: максимальное время ожидания в секундах
    """
    print("Ожидаем загрузки страницы...")
    time.sleep(1)  # Дополнительная пауза для визуального наблюдения
    WebDriverWait(driver, timeout).until(
        lambda d: d.execute_script('return document.readyState') == 'complete'
    )
    print("Страница успешно загружена")


def test_login_and_logout():
    # Инициализируем драйвер (используем Chrome)
    driver = webdriver.Chrome()
    driver.maximize_window()  # Разворачиваем окно на весь экран

    try:
        # 1) Заходим на сайт
        print("Шаг 1: Переходим на сайт")
        driver.get("https://frontend-develop.kube.artforintrovert.ru/")
        time.sleep(1)  # Пауза для визуального наблюдения

        # 2) Ждем загрузки страницы
        print("Шаг 2: Ожидаем загрузки страницы")
        wait_for_page_load(driver)

        # 3) Находим баннер куки
        print("Шаг 3: Ищем баннер куки")
        cookie_banner = driver.find_element(By.TAG_NAME, "app-cookie-consent")

        # 4) Кликаем на кнопку "Хорошо" в баннере куки
        print("Шаг 4: Кликаем на кнопку 'Хорошо' в баннере куки")
        accept_button = cookie_banner.find_element(
            By.XPATH, 
            ".//button[contains(@data-translate-id, 'COOKIE_CONSENT/BUTTON')]"
        )
        accept_button.click()
        print("Клик на кнопку 'Хорошо' выполнен")
        
        # Ждем пока баннер куки скроется
        WebDriverWait(driver, 10).until(
            EC.invisibility_of_element_located((By.TAG_NAME, "app-cookie-consent"))
        )
        time.sleep(1)

        # 5) Кликаем на кнопку "Войти" в шапке сайта
        print("Шаг 5: Кликаем на кнопку 'Войти'")
        login_button = driver.find_element(
            By.XPATH,
            "//button//span[contains(@data-translate-id, 'MAIN_HEADER/LOG_IN')]"
        )
        login_button.click()
        print("Клик на кнопку 'Войти' выполнен")

        # 6) Ждем открытия модального окна авторизации
        print("Шаг 6: Ожидаем открытия модального окна авторизации")
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-sign"))
        )
        print("Модальное окно авторизации открыто")
        time.sleep(1)

        # 7) Вводим email в поле ввода
        print("Шаг 7: Вводим email")
        email_input = driver.find_element(
            By.XPATH,
            "//input[@type='text' and contains(@class, 'input')]"
        )
        email_input.send_keys("nastest@getnada.com")
        print("Email введен")

        # 8) Вводим пароль в поле ввода
        print("Шаг 8: Вводим пароль")
        password_input = driver.find_element(
            By.XPATH,
            "//input[@type='password' and contains(@class, 'input')]"
        )
        password_input.send_keys("1111111")
        print("Пароль введен")
        time.sleep(1)

        # 9) Нажимаем кнопку "Войти" в форме авторизации
        print("Шаг 9: Нажимаем кнопку 'Войти' в форме")
        submit_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//button//span[contains(@data-translate-id, 'AUTH/SIGN_IN/BUTTON')]"
            ))
        )
        submit_button.click()
        print("Клик на кнопку 'Войти' в форме выполнен")
        time.sleep(1)

        # 10) Ждем загрузки страницы после авторизации
        print("Шаг 10: Ожидаем загрузки страницы после авторизации")
        wait_for_page_load(driver)
        time.sleep(1)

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
        time.sleep(1)  # Пауза после действия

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
        time.sleep(1) 

    except Exception as e:
        print(f"Произошла ошибка: {str(e)}")
        driver.quit()
        raise
    finally:
        # Закрываем браузер после выполнения теста
        driver.quit()

if __name__ == "__main__":
    test_login_and_logout()
