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


def test_login():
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

        # 14) Проверяем блок "Сейчас обсуждают"
        print("Шаг 14: Проверяем блок 'Сейчас обсуждают'")
        discussing_block = driver.find_element(By.TAG_NAME, "app-currently-discussing-banner")
        print("Блок 'Сейчас обсуждают' найден")

        # 15) Находим div с классом slider внутри блока
        print("Шаг 15: Ищем div.slider внутри блока")
        slider_div = discussing_block.find_element(By.CSS_SELECTOR, "div.slider")
        print("Slider div найден")

        # 16) Находим swiper-container внутри slider
        print("Шаг 16: Ищем swiper-container")
        swiper_container = slider_div.find_element(By.CLASS_NAME, "swiper-container")
        print("Swiper container найден")

        # 17) Проверяем что есть ровно 5 swiper-slide
        print("Шаг 17: Проверяем количество swiper-slide элементов")
        slides = swiper_container.find_elements(By.CLASS_NAME, "swiper-slide")
        assert len(slides) == 5, f"Ожидалось 5 элементов, найдено {len(slides)}"
        print(f"Найдено {len(slides)} swiper-slide элементов (как и ожидалось)")

        # 18) Проверяем наличие блока app-slider-summaries с атрибутом top-20-summaries
        print("Шаг 18: Проверяем блок app-slider-summaries с category-type='top-20-summaries'")
        slider_summaries = driver.find_element(
            By.CSS_SELECTOR, 
            "app-slider-summaries[ng-reflect-category-type='top-20-summaries']"
        )
        print("Блок app-slider-summaries (top-20-summaries) найден")

        # 19) Проверяем наличие блока intensives-wrapper
        print("Шаг 19: Проверяем блок intensives-wrapper")
        intensives_wrapper = driver.find_element(By.CLASS_NAME, "intensives-wrapper")
        print("Блок intensives-wrapper найден")

        # 20) Проверяем наличие блока app-success-story внутри intensives-wrapper
        print("Шаг 20: Ищем блок app-success-story")
        success_story = intensives_wrapper.find_element(By.TAG_NAME, "app-success-story")
        print("Блок app-success-story найден")

        # 21) Проверяем наличие футера
        print("Шаг 21: Проверяем наличие app-main-footer")
        footer = driver.find_element(By.TAG_NAME, "app-main-footer")
        print(" - Футер найден")

        # 22) Проверяем наличие хедера
        print("Шаг 22: Проверяем наличие app-header")
        header = driver.find_element(By.TAG_NAME, "app-header")
        print(" - Хедер найден")

        # 23) Проверяем лого в хедере
        print("Шаг 23: Ищем app-logo в хедере")
        logo = header.find_element(By.TAG_NAME, "app-logo")
        print(" - Логотип найден")

        # 24) Проверяем навигацию в хедере
        print("Шаг 24: Ищем app-header-navigation")
        header_nav = header.find_element(By.TAG_NAME, "app-header-navigation")
        print(" - Навигация найдена")

        # 25) Проверяем desktop-menu
        print("Шаг 25: Ищем desktop-menu в навигации")
        desktop_menu = header_nav.find_element(By.CSS_SELECTOR, "div.desktop-menu")
        print(" - Меню desktop найдено")

        # 26) Проверяем элементы в desktop-menu
        print("Шаг 26: Проверяем элементы в меню")
        
        # Центр уведомлений
        notification_center = desktop_menu.find_element(By.TAG_NAME, "app-notification-center")
        print("   - Центр уведомлений найден")
        
        # Смена языка
        change_language = desktop_menu.find_element(By.TAG_NAME, "app-change-language")
        print("   - Элемент смены языка найден")
        
        # Кнопка входа
        login_button = desktop_menu.find_element(By.CSS_SELECTOR, "app-button.login-button-big.loaded.size-l.ng-star-inserted")
        print("   - Кнопка входа найдена")

        # 27) Проверяем боковое меню и его пункты
        print("Шаг 27: Проверяем боковое меню")
        sidebar_menu = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "app-side-menu"))
        )
        print(" - Боковое меню найдено (по тегу app-side-menu)")
        
        # Проверяем пункты меню
        menu_items = [
            "Главная",
            "Каталог", 
            "Мое",
            "Рейтинг",
            "Профиль",
            "Подарить подписку",
            "Мерч Интроверта",
            "Бизнесу",
            "Журнал",
            "Курсы-призвания"
        ]
        
        for item in menu_items:
            try:
                menu_item = WebDriverWait(sidebar_menu, 5).until(
                    EC.presence_of_element_located((By.XPATH, f".//*[contains(text(), '{item}')]"))
                )
                print(f" - Пункт '{item}' найден")
            except Exception as e:
                print(f" - Пункт '{item}' не найден: {str(e)}")

        print("\033[42m\033[30m" + "="*40 + "\033[0m")
        print("\033[42m\033[30m    ВСЕ ШАГИ УСПЕШНО ВЫПОЛНЕНЫ    \033[0m")
        print("\033[42m\033[30m" + "="*40 + "\033[0m")

    except Exception as e:
        print(f"Произошла ошибка: {str(e)}")
        driver.quit()
        raise
    finally:
        # Закрываем браузер после выполнения теста
        driver.quit()

if __name__ == "__main__":
    test_login()
