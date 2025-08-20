"""
Выбор тарифа (RU) — хелперы для работы с тарифами в фин.модуле.
"""
from time import sleep
import random
from typing import Optional
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def _get_tariff_blocks(driver, wait_seconds: int = 10):
    """
    Возвращает список веб-элементов тарифов подписки.
    """
    return WebDriverWait(driver, wait_seconds).until(
        EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, "app-subscription-pay-tariffs div.tariff")
        )
    )


def select_tariff_by_index(driver, index: int = 0, wait_seconds: int = 10):
    """
    Выбирает тариф по индексу в блоке тарифов подписки.
    Возвращает веб-элемент выбранного тарифа.

    :param driver: Selenium WebDriver
    :param index: индекс тарифа (0 — первый, 1 — второй и т.д.)
    :param wait_seconds: таймаут ожидания появления блоков
    :return: WebElement выбранного тарифа
    """
    tariff_blocks = _get_tariff_blocks(driver, wait_seconds)

    if index < 0 or index >= len(tariff_blocks):
        raise IndexError(
            f"Тариф с индексом {index} не найден. Доступно тарифов: {len(tariff_blocks)}"
        )

    el = tariff_blocks[index]
    el.click()
    sleep(1)  # небольшая пауза для применения UI-состояния
    return el


def select_second_tariff(driver, wait_seconds: int = 10):
    return select_tariff_by_index(driver, index=1, wait_seconds=wait_seconds)


def select_random_tariff(driver, wait_seconds: int = 10, seed: Optional[int] = None) -> dict:
    """
    Выбирает случайный тариф из доступных и возвращает структуру с данными выбранного тарифа.

    :param driver: Selenium WebDriver
    :param wait_seconds: таймаут ожидания появления блоков
    :param seed: необязательный seed для детерминированности в отладке
    :return: dict с полями:
        - index: индекс выбранного тарифа (int)
        - element: WebElement выбранного тарифа
        - text: текстовое содержимое элемента тарифа (str)
    """
    tariff_blocks = _get_tariff_blocks(driver, wait_seconds)
    if not tariff_blocks:
        raise RuntimeError("Не найдены блоки тарифов подписки")

    rng = random.Random(seed) if seed is not None else random
    idx = rng.randrange(len(tariff_blocks))
    el = tariff_blocks[idx]
    el.click()
    sleep(1)
    return {"index": idx, "element": el, "text": el.text}
