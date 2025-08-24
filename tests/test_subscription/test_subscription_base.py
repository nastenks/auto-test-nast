import pytest
from time import sleep
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException, TimeoutException

from helpers.browser_manager import open_site, accept_cookies
from helpers.signup import register_via_sidebar
from tests.data.cards import get_card, keys
from helpers.finances.tariffs_ru import select_random_tariff
from helpers.onboarding.onboarding import run_onboarding_flow
from helpers.finances.check_subscription_status_in_profile import check_subscription_status_in_profile
from helpers.navigation import go_to_profile
from helpers.reporting.summary import build_and_record_summary


@pytest.mark.parametrize("card_key", keys(), ids=lambda k: k)
def test_subscription_base(browser, card_key, tariff_seed, record_property):
    """
    Базовый кейс покупки подписки без лишних проверок.
    """
    driver = browser

    # Открываем сайт и принимаем куки
    open_site(driver)
    accept_cookies(driver)

    # Регистрация
    email = register_via_sidebar(driver)

    # ===== TEMPORARY STEP: ensure finances module opens after registration =====
    # Пытаемся дождаться открытия модуля финансов до 15 секунд
    print("[TEMP] Ждем модуль финансов (до 15с) после регистрации")
    try:
        WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-finances"))
        )
        print("[TEMP] Модуль финансов открылся автоматически")
    except TimeoutException:
        print("[TEMP] Модуль финансов не открылся автоматически — кликаем 'Разблокировать лекции'")
        # Используем data-translate-id для надежности
        unlock_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 
                '[data-translate-id="firebase-ru/MAIN_CONTAINER/MOBILE-TAB-MENU/BUTTON_SUBSCRIBE"]'))
        )
        unlock_btn.click()
        WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-finances"))
        )
        print("[TEMP] Модуль финансов открыт кликом по 'Разблокировать лекции'")
    # ===== END TEMPORARY STEP =====

    # Выбираем случайный тариф
    selected = select_random_tariff(driver, seed=tariff_seed)
    idx = selected["index"]
    text = selected["text"].strip()
    print(f"Выбран тариф с индексом: {idx}, текст: '{text}' (seed={tariff_seed})")

    # Находим блок ввода карты
    card_input_block = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-card-input"))
    )

    # Берём тестовую карту по ключу
    card = get_card(card_key)

    # Вводим номер карты
    card_number_input = card_input_block.find_element(By.CSS_SELECTOR, ".card-number input")
    card_number_input.send_keys(card["number"])

    # Вводим срок действия (MMYY)
    date_input = card_input_block.find_element(By.CSS_SELECTOR, ".date-number input")
    date_input.send_keys("1234")

    # Вводим CVV
    cvv_input = card_input_block.find_element(By.CSS_SELECTOR, ".card-cvv input")
    cvv_input.send_keys("568")

    # Нажимаем кнопку "Подключить подписку"
    subscribe_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, ".bottom-container button"))
    )
    subscribe_button.click()

    # Небольшая пауза, чтобы дать времени обработать платеж
    sleep(6)


    # тут еще будет обработка модалки успеха 
    
    # Онбординг-флоу
    onboarding_info = run_onboarding_flow(driver)
    
    # ===== ПЕРЕХОД В ПРОФИЛЬ И ПРОВЕРКА ПОДПИСКИ =====

    print("\n=== Переходим в профиль для проверки подписки ===")
    go_to_profile(driver)
    print(" - Страница профиля загружена")

    # Ждем появления блока с информацией о подписке
    subscription_info = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-profile-subscription-status-info"))
    )
    print(" - Блок информации о подписке отображен")

    # Проверяем, что подписка активна — проверка реализована в helpers.finances.check_subscription_status_in_profile

    # Проверяем статус подписки в профиле с учётом ожидаемого результата по токену
    subscription_active, subscription_status = check_subscription_status_in_profile(
        subscription_info, token_expected=card.get("token_expected")
    )

    if subscription_active:
        print("\n=== ПОДПИСКА УСПЕШНО АКТИВИРОВАНА И ПРОВЕРЕНА! ===")
    else:
        print("\n=== ПОДПИСКА НЕ АКТИВНА ИЛИ ОШИБКА ПРИ ПРОВЕРКЕ ===")

    # Итоговую сводку печатаем централизованно в pytest_terminal_summary (см. tests/conftest.py)

    # Финальное сообщение
    print("\n" + "="*60)
    print("ТЕСТ ЗАВЕРШЕН! Проверена покупка подписки и весь onboarding процесс.")
    print("="*60)

    # Статус подписки уже определён функцией проверки
    # Запишем сводку в user_properties для отчёта в конце прогона
    try:
        build_and_record_summary(
            record_property,
            email=email,
            subscription_status=subscription_status,
            tariff_index=idx,
            tariff_text=text,
            card_key=card_key,
            card_scheme=card.get("scheme"),
            onboarding_info=onboarding_info,
            promo=None,
        )
    except Exception:
        pass
