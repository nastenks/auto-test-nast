"""
Оплата в фин. модуле — общий хелпер для прохождения процесса оплаты подписки.
"""
from time import sleep
from typing import Optional, Dict, Any

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from helpers.finances.tariffs_ru import select_random_tariff


def pay_in_finances_module(
    driver,
    card: Dict[str, Any],
    tariff_seed: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Проходит процесс оплаты подписки в модуле финансов:
    - гарантирует открытие модуля финансов (при необходимости кликает "Разблокировать лекции")
    - выбирает случайный тариф (детерминируемо через seed)
    - вводит данные карты
    - нажимает кнопку оплаты и ждёт несколько секунд

    Возвращает dict с данными выбранного тарифа:
    { "index": int, "text": str }
    """

    # Гарантируем, что модуль финансов открыт
    try:
        WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-finances"))
        )
        print("[TEMP] Модуль финансов открылся автоматически")
    except TimeoutException:
        print("[TEMP] Модуль финансов не открылся автоматически — кликаем 'Разблокировать лекции'")
        unlock_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((
                By.CSS_SELECTOR,
                '[data-translate-id="firebase-ru/MAIN_CONTAINER/MOBILE-TAB-MENU/BUTTON_SUBSCRIBE"]'
            ))
        )
        unlock_btn.click()
        WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-finances"))
        )
        print("[TEMP] Модуль финансов открыт кликом по 'Разблокировать лекции'")

    # Выбираем тариф
    selected = select_random_tariff(driver, seed=tariff_seed)
    idx = selected["index"]
    text = selected["text"].strip()
    print(f"Выбран тариф с индексом: {idx}, текст: '{text}' (seed={tariff_seed})")

    # Находим блок ввода карты
    card_input_block = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-card-input"))
    )

    # Вводим данные карты
    card_number_input = card_input_block.find_element(By.CSS_SELECTOR, ".card-number input")
    card_number_input.send_keys(card["number"])

    date_input = card_input_block.find_element(By.CSS_SELECTOR, ".date-number input")
    date_input.send_keys("1234")

    cvv_input = card_input_block.find_element(By.CSS_SELECTOR, ".card-cvv input")
    cvv_input.send_keys("568")

    # Нажимаем кнопку "Подключить подписку"
    subscribe_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, ".bottom-container button"))
    )
    subscribe_button.click()

    # Небольшая пауза, чтобы дать времени обработать платеж
    sleep(6)

    return {"index": idx, "text": text}
