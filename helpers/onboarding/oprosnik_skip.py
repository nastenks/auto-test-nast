from time import sleep
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def skip_oprosnik(driver):
    """
    Закрывает модалку опросника (опрос перед видео) нажатием на app-button.close-button
    """
    # Ждем загрузки модалки опросника
    print("Ждем загрузки модалки опросника")
    sleep(3)  # Даем время для загрузки следующего экрана
    print(" - Следующая модалка загружена (предположительно)")

    # Закрываем модалку опросника: клик по app-button.close-button
    print("Закрываем модалку опросника")
    close_btn = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "app-button.close-button"))
    )
    close_btn.click()
    print(" - Модалка опросника закрыта")
    sleep(1)
