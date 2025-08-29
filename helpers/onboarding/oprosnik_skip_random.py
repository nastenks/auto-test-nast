from time import sleep
import random
from typing import Optional
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from .oprosnik import (
    first_survey,
    second_survey,
    third_survey,
    fourth_survey,
    fifth_survey,
    sixth_survey,
)


SURVEY_STEPS = [
    first_survey,
    second_survey,
    third_survey,
    fourth_survey,
    fifth_survey,
    sixth_survey,
]


def _try_close_modal(driver, timeout=5) -> bool:
    """
    Пытается закрыть модалку опросника по кнопке "крестик".
    Возвращает True, если кнопка найдена и клик сработал, иначе False.
    """
    try:
        close_btn = WebDriverWait(driver, timeout).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "app-button.close-button"))
        )
        close_btn.click()
        print(" - Модалка опросника закрыта (кнопкой)")
        sleep(1)
        return True
    except Exception:
        return False


def skip_oprosnik_random(driver, steps: Optional[int] = None):
    """
    Рандомно закрывает модалку опросника на одном из экранов:
      - 0: закрыть сразу (как skip)
      - 1..5: пройти указанное число экранов, затем закрыть кнопкой
      - 6: пройти все 6 экранов (модалка закроется естественным образом)

    Аргумент steps позволяет зафиксировать число экранов; если None — выбирается случайно [0..6].
    """
    # Выбор шага закрытия
    if steps is None:
        steps = random.randint(0, 6)
    assert 0 <= steps <= 6, "steps должен быть в диапазоне [0..6]"

    print(f"[oprosnik_skip_random] План: пройти {steps} экран(ов) и закрыть")

    if steps == 0:
        # Закрываем сразу, как в skip_oprosnik
        if not _try_close_modal(driver, timeout=10):
            # Небольшая пауза и повтор — иногда модалка еще не успела появиться/стать кликабельной
            sleep(2)
            assert _try_close_modal(driver, timeout=10), "Не удалось закрыть модалку опросника сразу"
        return {
            "mode": "closed_immediately",
            "passed": 0,
        }

    # Идем по вопросам по порядку, переиспользуя существующие проверки
    passed = 0
    for i in range(steps):
        print(f"[oprosnik_skip_random] Шаг {i+1} из {steps}")
        SURVEY_STEPS[i](driver)
        passed += 1
        sleep(1)

    if steps < 6:
        # После прохождения N<6 экранов — закрыть модалку
        assert _try_close_modal(driver, timeout=10), "Не удалось закрыть модалку опросника после части шагов"
        mode = "closed_midway"
    else:
        # Пройдено 6 экранов — модалка закрыта естественно
        mode = "completed_all"

    return {
        "mode": mode,
        "passed": passed,
    }
