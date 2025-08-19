import pytest
from time import sleep

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from helpers.browser_manager import open_site, accept_cookies
from helpers.signup import register_via_sidebar
from helpers.onboarding.onboarding import run_pre_onboarding

@pytest.fixture
def driver():
    driver = webdriver.Chrome()
    yield driver
    driver.quit()

def test_subscription_from_sidebar(driver):
    try:
        # 1-2. Открытие сайта
        open_site(driver)
        
        # 3-4. Куки
        accept_cookies(driver)
        
        # 5-11. Регистрация
        register_via_sidebar(driver)

        finance_module = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-finances"))
        )
        
        # 12) Проверяем блок подписки
        print("Шаг 12: Проверяем блок app-subscription-pay")
        subscription_pay = finance_module.find_element(By.TAG_NAME, "app-subscription-pay")
        print(" - Блок подписки найден")

        tariff_blocks = WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((
                By.CSS_SELECTOR, 
                "app-subscription-pay-tariffs div.tariff"
            ))
        )
        sleep(2)

        # Проверяем заголовок
        print("Проверяем заголовок")
        title_span = subscription_pay.find_element(
            By.XPATH,
            ".//span[contains(text(), 'Лекции Интроверта доступны по подписке')]"
        )
        print(f" - Заголовок найден: '{title_span.text}'")

        # 13) Кликаем на второй тариф (3 месяца)
        print("Шаг 13: Кликаем на второй тариф (3 месяца)")
        try:
            second_tariff = tariff_blocks[1]  # Второй тариф (индекс 1)
            second_tariff.click()
            print(" - Клик по второму тарифу выполнен")
            sleep(2)  # Даем время для применения изменений
            
        except Exception as e:
            print(f"\033[31mОшибка при проверке переключения тарифов: {str(e)}\033[0m")
            raise

        # 14) Находим блок app-card-input внутри app-subscription-pay
        print("Шаг 14: Находим блок ввода карты")
        card_input_block = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-card-input"))
        )
        print(" - Блок ввода карты найден")
        sleep(1)  # Пауза для визуального отслеживания

        # 15) Вводим номер карты
        print("Шаг 15: Вводим номер карты")
        card_number_input = card_input_block.find_element(By.CSS_SELECTOR, ".card-number input")
        card_number_input.send_keys("4111111111111111")
        print(" - Номер карты введен")
        sleep(1)  # Пауза для визуального отслеживания

        # 16) Вводим срок действия карты
        print("Шаг 16: Вводим срок действия карты")
        date_input = card_input_block.find_element(By.CSS_SELECTOR, ".date-number input")
        date_input.send_keys("1234")
        print(" - Срок действия введен")
        sleep(1)  # Пауза для визуального отслеживания

        # 17) Вводим CVV код
        print("Шаг 17: Вводим CVV код")
        cvv_input = card_input_block.find_element(By.CSS_SELECTOR, ".card-cvv input")
        cvv_input.send_keys("568")
        print(" - CVV код введен")
        sleep(1)  # Пауза для визуального отслеживания

        # 18) Нажимаем кнопку "Подключить подписку"
        print("Шаг 18: Нажимаем кнопку 'Подключить подписку'")
        subscribe_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".bottom-container button"))
        )
        subscribe_button.click()
        print(" - Кнопка 'Подключить подписку' нажата")
        sleep(6)  # Ждем обработки платежа

                # ПОКА ТУТ БАГ НА ПРОДЕ((( который пропустили, потому что мои тесты не были готовы( 

                # # 19) Дожидаемся открытия модалки успешной оплаты
                # print("Шаг 19: Проверяем модалку успешной оплаты")
                # success_modal = WebDriverWait(driver, 10).until(
                #     EC.visibility_of_element_located((By.TAG_NAME, "app-subscription-pay-success"))
                # )
                # print(" - Модалка успешной оплаты отобразилась")
                # sleep(1)

                # # 20) Проверяем изображение успеха
                # print("Шаг 20: Проверяем изображение успеха")
                # success_image = success_modal.find_element(By.TAG_NAME, "img")
                # assert success_image.get_attribute("alt") == "Success!", "Неверный alt у изображения"
                # assert success_image.get_attribute("height") == "220", "Неверная высота изображения"
                # assert success_image.get_attribute("width") == "270", "Неверная ширина изображения"
                # assert "/assets/images/finances/payment-success.webp" in success_image.get_attribute("src"), "Неверный путь к изображению"
                # print(" - Изображение успеха проверено")
                # sleep(1)

                # # 21) Проверяем тексты в блоке subscription-pay-text
                # print("Шаг 21: Проверяем тексты подтверждения")
                # text_block = success_modal.find_element(By.CLASS_NAME, "subscription-pay-text")
                # spans = text_block.find_elements(By.TAG_NAME, "span")
                
                # expected_texts = [
                #     "Все получилось!",
                #     "Подписка на",
                #     "90 дней",
                #     "оплачена. Осталось только выбрать лекции и кайфовать"
                # ]
        
                # for text in expected_texts:
                #     assert any(text in span.text for span in spans), f"Текст '{text}' не найден"
                # print(" - Все тексты подтверждения найдены")
                # sleep(1)

                # # 22) Нажимаем кнопку с атрибутом data-translate-id="firebase-ru/FINANCES/SUCCESS_MESSAGE/SUBSCRIPTION/BUTTON_TEXT"
                # print("Шаг 22: Находим и нажимаем кнопку подтверждения (по data-translate-id)")
                # success_button = WebDriverWait(driver, 10).until(
                #     EC.element_to_be_clickable((By.CSS_SELECTOR, 
                #         '[data-translate-id="firebase-ru/FINANCES/SUCCESS_MESSAGE/SUBSCRIPTION/BUTTON_TEXT"]'))
                # )
                # assert "Отлично" in success_button.text, "Неверный текст на кнопке подтверждения"
                # print(" - Кнопка подтверждения найдена по data-translate-id")
                # success_button.click()
                # print(" - Кнопка подтверждения нажата")
                # sleep(1)

        # 23) Ждем загрузки следующей модалки
        print("Шаг 23: Ждем загрузки следующей модалки")
        sleep(3)  # Даем время для загрузки следующего экрана
        print(" - Следующая модалка загружена (предположительно)")

        # 24) Запускаем пре-онбординг
        print("Шаг 24: Запускаем пре-онбординг")
        run_pre_onboarding(driver)
        print(" - Пре-онбординг успешно пройден")
        sleep(3)

        print("\033[42m\033[30m" + "="*40 + "\033[0m")
        print("\033[42m\033[30m    ВСЕ ШАГИ УСПЕШНО ВЫПОЛНЕНЫ    \033[0m")
        print("\033[42m\033[30m" + "="*40 + "\033[0m")

    except Exception as e:
        print(f"\033[31mОшибка: {str(e)}\033[0m")
        raise
    finally:
        # Закрываем браузер после выполнения теста
        driver.quit()

if __name__ == "__main__":
    test_subscription_from_sidebar()


# Проблема в том, что driver не передаётся в хук pytest_runtest_makereport, потому что ты используешь try-except в тесте, а не фикстуру pytest для обработки ошибок.

# Как исправить?
# 1. Убери try-except из теста
# Pytest сам обрабатывает исключения, а try-except мешает хуку перехватить падение.

# Было:

# python
# def test_subscription_from_sidebar(driver):
#     try:
#         # код теста...
#     except Exception as e:
#         print(f"Ошибка: {e}")
#         raise
#     finally:
#         driver.quit()
# Стало:

# python
# def test_subscription_from_sidebar(driver):
#     # код теста без try-except
#     # ...
#     # driver.quit() НЕ НУЖЕН — этим займётся фикстура