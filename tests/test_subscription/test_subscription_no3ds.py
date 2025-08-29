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
from tests.data.cards import get_card, keys_no3ds_ok
from helpers.finances.oplata_v_fin_module import pay_in_finances_module
from helpers.onboarding.onboarding import run_onboarding_flow
from helpers.onboarding.success_modal import handle_success_modal
from helpers.finances.check_subscription_status_in_profile import check_subscription_status_in_profile
from helpers.navigation import go_to_profile
from helpers.reporting.summary import build_and_record_summary


@pytest.mark.parametrize("card_key", keys_no3ds_ok(), ids=lambda k: k)
def test_subscription_no3ds(browser, card_key, tariff_seed, record_property):
    """
    Базовый кейс покупки подписки без лишних проверок.
    """
    driver = browser

    # Открываем сайт и принимаем куки
    open_site(driver)
    accept_cookies(driver)

    # Регистрация
    email = register_via_sidebar(driver)

    # Берём тестовую карту по ключу
    card = get_card(card_key)

    # Проходим оплату в фин. модуле 
    pay_result = pay_in_finances_module(driver, card=card, tariff_seed=tariff_seed)
    idx = pay_result["index"]
    text = pay_result["text"]

    # ===== ОБРАБОТКА МОДАЛКИ УСПЕХА =====
    handle_success_modal(driver, idx)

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