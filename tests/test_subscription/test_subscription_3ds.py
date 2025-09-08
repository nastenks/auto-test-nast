import pytest
from time import sleep
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import allure
import json

from helpers.browser_manager import open_site, accept_cookies
from helpers.signup import register_via_sidebar
from tests.data.cards import get_card, keys_3ds_ok
from helpers.finances.oplata_v_fin_module import pay_in_finances_module
from helpers.finances.handle_3ds_auth import handle_3ds_authentication
from helpers.onboarding.onboarding import run_onboarding_flow
from helpers.onboarding.success_modal import handle_success_modal
from helpers.finances.check_subscription_status_in_profile import check_subscription_active
from helpers.navigation import go_to_profile
from helpers.reporting.summary import write_test_summary


@pytest.mark.parametrize("card_key", keys_3ds_ok(), ids=lambda k: k)
def test_subscription_3ds(browser, card_key, tariff_seed, record_property):
    driver = browser

    # Открываем сайт и принимаем куки
    with allure.step("Открываем сайт и принимаем куки"):
        open_site(driver)
        accept_cookies(driver)

    # Регистрация
    with allure.step("Проходим регистрацию через сайдбар"):
        email = register_via_sidebar(driver)

    # Берём тестовую карту по ключу
    with allure.step(f"Берём тестовую карту по ключу: {card_key}"):
        card = get_card(card_key)

    # Проходим оплату в фин. модуле 
    with allure.step("Проходим оплату в финансовом модуле"):
        pay_result = pay_in_finances_module(driver, card=card, tariff_seed=tariff_seed)
        idx = pay_result["index"]
        text = pay_result["text"]

    # ===== ОБРАБОТКА 3DS АУТЕНТИФИКАЦИИ =====
    with allure.step("Проходим 3DS аутентификацию"):
        handle_3ds_authentication(driver)

    # ===== ОБРАБОТКА МОДАЛКИ УСПЕХА =====
    with allure.step("Обрабатываем модалку успешной оплаты"):
        handle_success_modal(driver, idx)

    # Онбординг-флоу
    with allure.step("Проходим онбординг-флоу"):
        onboarding_info = run_onboarding_flow(driver)
    
    # ===== ПЕРЕХОД В ПРОФИЛЬ И ПРОВЕРКА ПОДПИСКИ =====
    with allure.step("Переходим в профиль и дожидаемся блока статуса подписки"):
        print("\n=== Переходим в профиль для проверки подписки ===")
        go_to_profile(driver)
        subscription_info = WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-profile-subscription-status-info"))
        )
    
    with allure.step("Проверяем статус подписки в профиле"):
        subscription_active, subscription_status = check_subscription_active(subscription_info)

    with allure.step("Результат проверки подписки"):
        if subscription_active:
            print("\n=== ПОДПИСКА УСПЕШНО АКТИВИРОВАНА И ПРОВЕРЕНА! ===")
        else:
            print("\n=== ПОДПИСКА НЕ АКТИВНА ИЛИ ОШИБКА ПРИ ПРОВЕРКЕ ===")

    # Финальное сообщение
    with allure.step("Финальное сообщение"):
        print("\n" + "="*60)
        print("ТЕСТ ЗАВЕРШЕН! Проверена покупка подписки и весь onboarding процесс.")
        print("="*60)

    # Запись сводки
    with allure.step("Записываем сводку теста в Allure"):
        # Прикрепляем сводку в Allure как JSON
        summary = {
            "user": {"email": email},
            "subscription": {"status": subscription_status},
            "tariff": {"index": idx, "text": text},
            "card": {"key": card_key, "scheme": card.get("scheme")},
            "promo": None,
            "onboarding": onboarding_info if isinstance(onboarding_info, dict) else {},
        }
        allure.attach(
            json.dumps(summary, ensure_ascii=False, indent=2),
            name="Test summary",
            attachment_type=allure.attachment_type.JSON,
        )

        # И продолжаем писать сводку в pytest properties (как и раньше)
        write_test_summary(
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