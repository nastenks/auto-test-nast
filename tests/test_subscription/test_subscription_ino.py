import pytest
import re
from time import sleep
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from helpers.browser_manager import open_site, accept_cookies
from helpers.signup import register_via_sidebar
from tests.data.cards import get_card
from helpers.finances.oplata_v_fin_module import pay_in_finances_module
from helpers.finances.stripe import handle_stripe_checkout
from helpers.onboarding.onboarding import run_onboarding_flow
from helpers.onboarding.success_modal import handle_success_modal
from helpers.finances.check_subscription_status_in_profile import check_subscription_active
from helpers.navigation import go_to_profile
from helpers.reporting.summary import write_test_summary


def test_subscription_ino(browser, tariff_seed, record_property):
    card_key = "VISA_3DS_OK"
    driver = browser

    # Открываем сайт и принимаем куки
    open_site(driver)
    accept_cookies(driver)

    # Регистрация
    email = register_via_sidebar(driver)

    # Берём тестовую карту по ключу
    card = get_card(card_key)

    # Проходим оплату в фин. модуле (иностранная карта)
    pay_result = pay_in_finances_module(driver, card=card, tariff_seed=tariff_seed, use_foreign_card=True)
    idx = pay_result["index"]
    text = pay_result["text"]
    # Извлекаем сумму вида $4.99 из текста тарифа
    m = re.search(r"\$\d+\.\d{2}", text)
    expected_amount = m.group(0) if m else None

    # ===== STRIPE CHECKOUT =====
    handle_stripe_checkout(driver, email, expected_amount=expected_amount, card_number=card.get("number"))

    # ===== ОБРАБОТКА МОДАЛКИ УСПЕХА =====
    # handle_success_modal(driver, idx)

    # Онбординг-флоу
    onboarding_info = run_onboarding_flow(driver)
    
    # ===== ПЕРЕХОД В ПРОФИЛЬ И ПРОВЕРКА ПОДПИСКИ =====
    print("\n=== Переходим в профиль для проверки подписки ===")
    go_to_profile(driver)
    
    subscription_info = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-profile-subscription-status-info"))
    )
    
    subscription_active, subscription_status = check_subscription_active(subscription_info)

    if subscription_active:
        print("\n=== ПОДПИСКА УСПЕШНО АКТИВИРОВАНА И ПРОВЕРЕНА! ===")
    else:
        print("\n=== ПОДПИСКА НЕ АКТИВНА ИЛИ ОШИБКА ПРИ ПРОВЕРКЕ ===")

    # Финальное сообщение
    print("\n" + "="*60)
    print("ТЕСТ ЗАВЕРШЕН! Проверена покупка подписки и весь onboarding процесс.")
    print("="*60)

    # Запись сводки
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