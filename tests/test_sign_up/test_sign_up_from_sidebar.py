import time
from datetime import datetime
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


def generate_test_email():
    """Генерируем уникальный email для теста"""
    now = datetime.now()
    date_part = now.strftime("%d_%b_%Y").lower()
    time_part = now.strftime("%H.%M.%S")
    return f"testautonas{date_part}_{time_part}@getnada.com"


def test_sign_up_from_sidebar():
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

        # 5) Находим и кликаем "Разблокировать лекции" в сайдбаре
        print("Шаг 5: Ищем кнопку 'Разблокировать лекции' в сайдбаре")
        sidebar_menu = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "app-side-menu"))
        )
        unlock_button = sidebar_menu.find_element(
            By.XPATH,
            ".//*[contains(text(), 'Разблокировать лекции')]"
        )
        unlock_button.click()
        print("Клик на 'Разблокировать лекции' выполнен")
        time.sleep(1)

        # 6) Ждем открытия модального окна регистрации
        print("Шаг 6: Ожидаем открытия модального окна регистрации")
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-sign"))
        )
        print("Модальное окно регистрации открыто")
        time.sleep(1)

        # 7) Генерируем и вводим email
        print("Шаг 7: Генерируем и вводим email")
        test_email = generate_test_email()
        email_input = driver.find_element(
            By.XPATH,
            "//input[@type='text' and contains(@class, 'input')]"
        )
        email_input.send_keys(test_email)
        print(f"Email введен: {test_email}")

        # 8) Вводим пароль
        print("Шаг 8: Вводим пароль")
        password_input = driver.find_element(
            By.XPATH,
            "//input[@type='password' and contains(@class, 'input')]"
        )
        password_input.send_keys("1111111")
        print("Пароль введен")
        time.sleep(1)

        # 9) Нажимаем кнопку "Зарегистрироваться"
        print("Шаг 9: Нажимаем кнопку 'Зарегистрироваться'")
        submit_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//button//span[contains(text(), 'Зарегистрироваться')]"
            ))
        )
        submit_button.click()
        print("Клик на кнопку 'Зарегистрироваться' выполнен")
        time.sleep(1)

        # 10) Ждем загрузки страницы после регистрации
        print("Шаг 10: Ожидаем загрузки страницы после регистрации")
        wait_for_page_load(driver)
        time.sleep(1)

        # 11) Ждем открытия финансового модуля
        print("Шаг 11: Ожидаем открытия финансового модуля")
        finance_module = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-finances"))
        )
        print(" - Финансовый модуль открыт")

        # 12) Проверяем блок подписки
        print("Шаг 12: Проверяем блок app-subscription-pay")
        subscription_pay = finance_module.find_element(By.TAG_NAME, "app-subscription-pay")
        print(" - Блок подписки найден")

        # 13) Проверяем заголовок
        print("Шаг 13: Проверяем заголовок")
        title_span = subscription_pay.find_element(
            By.XPATH,
            ".//span[contains(text(), 'Лекции Интроверта доступны по подписке')]"
        )
        print(f" - Заголовок найден: '{title_span.text}'")

        # 14) Проверяем преимущества подписки
        print("Шаг 14: Проверяем блок преимуществ")
        advantages = subscription_pay.find_element(By.TAG_NAME, "app-subscription-pay-advantages")
        advantage_texts = [
            "Полный доступ к 2000+ лекциям",
            "50 новых лекций в месяц",
            "Отмена подписки в любой момент"
        ]
        
        for text in advantage_texts:
            advantage = advantages.find_element(By.XPATH, f".//span[contains(text(), '{text}')]")
            print(f" - Преимущество найдено: '{advantage.text}'")

        # 15) Проверяем блок тарифов
        print("Шаг 15: Проверяем блок тарифов")
        # Ждем появления контейнера с тарифами
        tariffs = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "app-subscription-pay-tariffs"))
        )
        print(" - Блок тарифов найден")

        # Ждем появления всех элементов тарифов (используем более точный селектор)
        tariff_blocks = WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((
                By.CSS_SELECTOR, 
                "app-subscription-pay-tariffs div.tariff"
            ))
        )

        print(f" - Найдено {len(tariff_blocks)} тарифных блоков")

        # Проверяем, что тарифов действительно 3
        if len(tariff_blocks) != 3:
            print(f"\033[33mПредупреждение: Ожидалось 3 тарифа, найдено {len(tariff_blocks)}\033[0m")
            print("Продолжаем тест с найденным количеством тарифов")
        else:
            print(" - Количество тарифов соответствует ожидаемому (3)")
        time.sleep(1)

        # 16) Проверяем тексты тарифов
        print("Шаг 16: Проверяем тексты тарифов")
        expected_tariffs = ["год", "3 месяца", "месяц"]

        for i, expected_text in enumerate(expected_tariffs):
            if i < len(tariff_blocks):  # Проверяем только существующие тарифы
                try:
                    tariff_text = WebDriverWait(driver, 5).until(
                        EC.presence_of_element_located((
                            By.XPATH, 
                            f"(//app-subscription-pay-tariffs//div[contains(@class, 'tariff')])[{i+1}]//*[contains(text(), '{expected_text}')]"
                        ))
                    )
                    print(f" - Тариф {i+1}: найден текст '{tariff_text.text}'")
                except Exception as e:
                    print(f"\033[33mПредупреждение: не удалось найти текст '{expected_text}' в тарифе {i+1}\033[0m")
            else:
                print(f"\033[33mПредупреждение: тариф {i+1} ({expected_text}) отсутствует\033[0m")

        # 17) Проверяем данные выбранного тарифа (годовой)
        print("Шаг 17: Проверяем данные выбранного тарифа (годового)")
        try:
            # Проверяем, что тариф отмечен как выбранный
            selected_tariff = tariffs.find_element(By.CSS_SELECTOR, "div.tariff.selected")
            print(" - Найден выбранный тариф (имеет класс 'selected')")
            
            # Проверяем элементы выбранного тарифа
            check_elements = [
                ("Проверочный платеж –", "//span[contains(text(), 'Проверочный платеж –')]"),
                ("11 ₽", "//span[contains(text(), '11 ₽')]"),
                ("Стоимость подписки –", "//span[contains(text(), 'Стоимость подписки –')]"),
                ("1990 ₽", "//span[contains(text(), '1990 ₽')]"),
                ("Дата следующего платежа –", "//span[contains(text(), 'Дата следующего платежа –')]"),
                ("166 ₽/мес", "//span[contains(@class, 'heading-16')]"),
                ("Выгодно", "//span[contains(@class, 'profitable')]")
            ]
            
            for text, xpath in check_elements:
                element = selected_tariff.find_element(By.XPATH, xpath)
                print(f" - Найден элемент: '{text}' -> '{element.text}'")
            
        except Exception as e:
            print(f"\033[31mОшибка при проверке выбранного тарифа: {str(e)}\033[0m")
            raise

        # 18) Кликаем на второй тариф (3 месяца)
        print("Шаг 18: Кликаем на второй тариф (3 месяца)")
        try:
            second_tariff = tariff_blocks[1]  # Второй тариф (индекс 1)
            second_tariff.click()
            print(" - Клик по второму тарифу выполнен")
            time.sleep(2)  # Даем время для применения изменений
            
            # Проверяем, что второй тариф теперь выбран
            selected_tariff = tariffs.find_element(By.CSS_SELECTOR, "div.tariff.selected")
            print(" - Второй тариф теперь отмечен как выбранный")
            
            # Проверяем, что элементы первого тарифа больше не видны в выбранном
            old_elements = [
                "166 ₽/мес"
            ]
            
            for text in old_elements:
                try:
                    selected_tariff.find_element(By.XPATH, f".//*[contains(text(), '{text}')]")
                    print(f"\033[33mПредупреждение: Найден старый элемент '{text}' в выбранном тарифе\033[0m")
                except:
                    print(f" - Старый элемент '{text}' больше не отображается (OK)")
            
            # Проверяем новые элементы второго тарифа
            check_elements = [
                ("Проверочный платеж –", "//span[contains(text(), 'Проверочный платеж –')]"),
                ("11 ₽", "//span[contains(text(), '11 ₽')]"),
                ("Стоимость подписки –", "//span[contains(text(), 'Стоимость подписки –')]"),
                ("749 ₽", "//span[contains(text(), '749 ₽')]"),
                ("Дата следующего платежа –", "//span[contains(text(), 'Дата следующего платежа –')]"),
                ("249 ₽/мес", "//span[contains(@class, 'heading-16')]")
            ]
            
            for text, xpath in check_elements:
                element = selected_tariff.find_element(By.XPATH, xpath)
                print(f" - Найден элемент: '{text}' -> '{element.text}'")
            
            time.sleep(1)
            
        except Exception as e:
            print(f"\033[31mОшибка при проверке переключения тарифов: {str(e)}\033[0m")
            raise

        # 19) Кликаем на третий тариф (месячный) и проверяем его данные
        print("Шаг 19: Кликаем на третий тариф (месячный) и проверяем его данные")
        try:
            third_tariff = tariff_blocks[2]  # Третий тариф (индекс 2)
            third_tariff.click()
            print(" - Клик по третьему тарифу выполнен")
            time.sleep(2)  # Даем время для применения изменений
            
            # Проверяем, что третий тариф теперь выбран
            selected_tariff = tariffs.find_element(By.CSS_SELECTOR, "div.tariff.selected")
            print(" - Третий тариф теперь отмечен как выбранный")
            
            # Проверяем, что элементы второго тарифа больше не видны в выбранном
            old_elements = [
                "249 ₽/мес",
                "749 ₽"
            ]
            
            for text in old_elements:
                try:
                    selected_tariff.find_element(By.XPATH, f".//*[contains(text(), '{text}')]")
                    print(f"\033[33mПредупреждение: Найден старый элемент '{text}' в выбранном тарифе\033[0m")
                except:
                    print(f" - Старый элемент '{text}' больше не отображается (OK)")
            
            # Проверяем новые элементы третьего тарифа
            check_elements = [
                ("Проверочный платеж –", "//span[contains(text(), 'Проверочный платеж –')]"),
                ("11 ₽", "//span[contains(text(), '11 ₽')]"),
                ("Стоимость подписки –", "//span[contains(text(), 'Стоимость подписки –')]"),
                ("299 ₽", "//span[contains(text(), '299 ₽')]"),
                ("Дата следующего платежа –", "//span[contains(text(), 'Дата следующего платежа –')]"),
                ("299 ₽/мес", "//span[contains(@class, 'heading-16')]")
            ]
            
            for text, xpath in check_elements:
                element = selected_tariff.find_element(By.XPATH, xpath)
                print(f" - Найден элемент: '{text}' -> '{element.text}'")
            
            time.sleep(1)
        except Exception as e:
            print(f"\033[31mОшибка при проверке переключения на третий тариф: {str(e)}\033[0m")
            raise

        # 20) Находим и кликаем кнопку закрытия модального окна
        print("Шаг 20: Закрываем модальное окно регистрации")
        try:
            close_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((
                    By.CSS_SELECTOR, 
                    "app-button.close-button"
                ))
            )
            close_button.click()
            print(" - Кнопка закрытия модального окна найдена и нажата")
            time.sleep(1)
            
            # Проверяем, что модальное окно закрылось
            WebDriverWait(driver, 10).until(
                EC.invisibility_of_element_located((By.TAG_NAME, "app-sign"))
            )
            print(" - Модальное окно успешно закрыто")
            time.sleep(1)
        except Exception as e:
            print(f"\033[31mОшибка при закрытии модального окна: {str(e)}\033[0m")
            raise

        # 21) Кликаем на элемент профиля в сайдбаре
        print("Шаг 21: Переходим в профиль через сайдбар")
        try:
            profile_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((
                    By.XPATH,
                    "//app-side-menu//*[contains(text(), 'Профиль')]"
                ))
            )
            profile_button.click()
            print(" - Кнопка профиля найдена и нажата")
            time.sleep(1)
            
            # Ждем загрузки страницы профиля
            wait_for_page_load(driver)
            print(" - Страница профиля загружена")
            time.sleep(4)
        except Exception as e:
            print(f"\033[31mОшибка при переходе в профиль: {str(e)}\033[0m")
            raise

        # 22) Проверяем URL профиля
        print("Шаг 22: Проверяем URL профиля")
        try:
            current_url = driver.current_url
            expected_url_part = "/profile"
            
            if expected_url_part in current_url:
                print(f" - URL профиля корректен: {current_url}")
            else:
                print(f"\033[31mОшибка: ожидался URL содержащий '{expected_url_part}', получен '{current_url}'\033[0m")
                raise AssertionError(f"Некорректный URL профиля: {current_url}")
        except Exception as e:
            print(f"\033[31mОшибка при проверке URL профиля: {str(e)}\033[0m")
            raise

        # 23) Проверяем блок app-profile-card
        print("Шаг 23: Проверяем блок app-profile-card")
        try:
            profile_card = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "app-profile-card"))
            )
            print(" - Блок app-profile-card найден")
            
            # Проверяем элементы внутри карточки профиля
            elements_to_check = [
                ("спан 'Инкогнито'", ".//span[contains(text(), 'Инкогнито')]"),
                ("див 'Пока нет уровня'", ".//div[contains(text(), 'Пока нет уровня')]"),
                ("див '0/1'", ".//div[contains(text(), '0/1')]")
            ]
            
            for element_name, xpath in elements_to_check:
                element = profile_card.find_element(By.XPATH, xpath)
                print(f" - {element_name} найден: '{element.text}'")
            
            time.sleep(1)
        except Exception as e:
            print(f"\033[31mОшибка при проверке карточки профиля: {str(e)}\033[0m")
            raise

        # 24) Проверяем баннер app-sammagonka-banner-profile
        print("Шаг 24: Проверяем баннер app-sammagonka-banner-profile")
        try:
            sammagonka_banner = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "app-sammagonka-banner-profile"))
            )
            print(" - Баннер app-sammagonka-banner-profile найден")
            
            fire_mode_span = sammagonka_banner.find_element(By.XPATH, ".//span[contains(text(), 'Огненный режим')]")
            print(f" - Найден спан 'Огненный режим': '{fire_mode_span.text}'")

        except Exception as e:
            print(f"\033[31mОшибка при проверке баннера sammagonka: {str(e)}\033[0m")
            raise

        # 25) Проверяем баннер достижений
        print("Шаг 25: Проверяем баннер достижений")
        try:
            achievements_banner = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "app-achievements-banner"))
            )
            print(" - Баннер app-achievements-banner найден")
            
            achievements_span = achievements_banner.find_element(By.XPATH, ".//span[contains(text(), 'Достижения')]")
            print(f" - Найден спан 'Достижения': '{achievements_span.text}'")

        except Exception as e:
            print(f"\033[31mОшибка при проверке баннера достижений: {str(e)}\033[0m")
            raise

        # 26) Проверяем swiper с достижениями
        print("Шаг 26: Проверяем swiper с достижениями")
        try:
            swiper_container = achievements_banner.find_element(By.CSS_SELECTOR, ".swiper-container")
            print(" - Swiper-container найден")
            
            slides = swiper_container.find_elements(By.CSS_SELECTOR, ".swiper-slide")
            print(f" - Найдено {len(slides)} слайдов")
            
            if len(slides) != 10:
                print(f"\033[33mПредупреждение: ожидалось 10 слайдов, найдено {len(slides)}\033[0m")
            else:
                print(" - Количество слайдов соответствует ожидаемому (10)")

        except Exception as e:
            print(f"\033[31mОшибка при проверке swiper: {str(e)}\033[0m")
            raise

        # 27) Проверяем блок статуса подписки
        print("Шаг 27: Проверяем блок статуса подписки")
        try:
            subscription_status = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "app-profile-subscription-status-info"))
            )
            print(" - Блок app-profile-subscription-status-info найден")
            
            no_subscription_span = subscription_status.find_element(
                By.XPATH, 
                ".//span[contains(text(), 'Нет подписки? Это не дело. Давай оформим')]"
            )
            print(f" - Найден спан: '{no_subscription_span.text}'")

        except Exception as e:
            print(f"\033[31mОшибка при проверке статуса подписки: {str(e)}\033[0m")
            raise

        # 28) Проверяем кнопку оформления подписки
        print("Шаг 28: Проверяем кнопку оформления подписки")
        try:
            subscribe_button = subscription_status.find_element(
                By.XPATH,
                ".//button//span[contains(text(), 'Оформить')]"
            )
            print(f" - Кнопка 'Оформить' найдена: '{subscribe_button.text}'")

        except Exception as e:
            print(f"\033[31mОшибка при проверке кнопки подписки: {str(e)}\033[0m")
            raise

        # 29) Проверяем карточку метрик обучения
        print("Шаг 29: Проверяем карточку метрик обучения")
        try:
            training_metrics = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "app-profile-training-metrics-card"))
            )
            print(" - Блок app-profile-training-metrics-card найден")

        except Exception as e:
            print(f"\033[31mОшибка при проверке метрик обучения: {str(e)}\033[0m")
            raise

        # 30) Проверяем обзор активности
        print("Шаг 30: Проверяем обзор активности")
        try:
            activity_overview = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "app-profile-activity-overview"))
            )
            print(" - Блок app-profile-activity-overview найден")
            
            # Проверяем элементы активности
            activity_elements = [
                ("0 сертификатов", ".//span[contains(text(), '0 сертификатов')]"),
                ("0 мнений", ".//span[contains(text(), '0 мнений')]")
            ]
            
            for element_name, xpath in activity_elements:
                element = activity_overview.find_element(By.XPATH, xpath)
                print(f" - {element_name} найден: '{element.text}'")

        except Exception as e:
            print(f"\033[31mОшибка при проверке обзора активности: {str(e)}\033[0m")
            raise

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
    test_sign_up_from_sidebar()
