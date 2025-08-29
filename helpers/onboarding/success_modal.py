from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def handle_success_modal(driver, idx, timeout_visible: int = 15, timeout_invisible: int = 10) -> None:
    """
    Ожидает и обрабатывает модалку успешной оплаты подписки.

    - Проверяет появление модалки `app-subscription-pay-success`
    - Проверяет корректность изображения, заголовка и текста периода
    - Нажимает кнопку "Отлично" и ожидает скрытия модалки

    :param driver: Selenium WebDriver
    :param idx: индекс выбранного тарифа (0: 365 дней, 1: 90 дней, 2: 30 дней)
    :param timeout_visible: таймаут ожидания появления модалки
    :param timeout_invisible: таймаут ожидания скрытия модалки
    :return: None
    """

    print("\n=== Ожидаем появления модалки успеха ===")

    # Ждем появления модалки
    success_modal = WebDriverWait(driver, timeout_visible).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-subscription-pay-success"))
    )
    print(" - Модалка успеха отобразилась")

    # Проверяем картинку
    success_image = success_modal.find_element(By.TAG_NAME, "img")
    assert success_image.get_attribute("src").endswith("/assets/images/finances/payment-success.webp"), \
        "Неверное изображение в модалке успеха"
    print(" - Картинка успеха верная")

    # Проверяем заголовок
    title_element = success_modal.find_element(By.CSS_SELECTOR, ".heading-24")
    assert title_element.text == "Все получилось!", \
        f"Неверный заголовок. Ожидалось: 'Все получилось!', Получено: '{title_element.text}'"
    print(" - Заголовок верный")

    # Проверяем текст с периодом подписки
    subtitle_element = success_modal.find_element(By.CSS_SELECTOR, ".regular-14")
    subtitle_text = subtitle_element.text

    expected_periods = {
        0: "365 дней",
        1: "90 дней",
        2: "30 дней",
    }
    expected_period = expected_periods.get(idx)

    assert expected_period in subtitle_text, \
        f"Неверный период подписки. Ожидалось: '{expected_period}', Получено: '{subtitle_text}'"
    print(f" - Период подписки верный: {expected_period}")

    # Нажимаем кнопку "Отлично"
    success_button = success_modal.find_element(By.TAG_NAME, "button")
    assert success_button.text == "Отлично", \
        f"Неверный текст кнопки. Ожидалось: 'Отлично', Получено: '{success_button.text}'"

    success_button.click()
    print(" - Кнопка 'Отлично' нажата")

    # Ждем скрытия модалки
    WebDriverWait(driver, timeout_invisible).until(
        EC.invisibility_of_element_located((By.TAG_NAME, "app-subscription-pay-success"))
    )
    print(" - Модалка успеха закрыта")
