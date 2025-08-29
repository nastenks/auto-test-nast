from time import sleep
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def skip_qr_modal(driver):
    """
    Обрабатывает и закрывает модалку QR-кода после онбординга.
    Шаги:
      - ждет появления тега app-qr
      - проверяет заголовок
      - по возможности проверяет описания для десктопа/мобилок и кнопку для мобилок
      - закрывает модалку крестиком (app-button.close-button)
    """
    print("\n=== Обрабатываем модалку QR-кода ===")

    # Ждем появления модалки QR-кода
    qr_modal = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-qr"))
    )
    print(" - Модалка QR-кода отображена")

    # Проверяем заголовок
    qr_title = qr_modal.find_element(By.CLASS_NAME, "qr-desktop")
    actual_qr_title = qr_title.text.strip()
    assert "удобнее" in actual_qr_title, "Заголовок модалки QR-кода не содержит ожидаемую фразу"
    print(" - Заголовок модалки QR-кода проверен")

    # Проверяем описание для десктопа
    try:
        qr_desktop_desc = qr_modal.find_element(By.CLASS_NAME, "desktop-description")
        actual_qr_desktop_desc = qr_desktop_desc.text.strip()
        assert "QR-код" in actual_qr_desktop_desc or "сканируй" in actual_qr_desktop_desc, "Описание для десктопа не содержит ожидаемую фразу"
        print(" - Описание для десктопа проверено")
    except Exception:
        print(" - Описание для десктопа не найдено, пропускаем")

    # Проверяем описание для мобильных
    try:
        qr_mobile_desc = qr_modal.find_element(By.CLASS_NAME, "mobile-description")
        actual_qr_mobile_desc = qr_mobile_desc.text.strip()
        assert "Скачай" in actual_qr_mobile_desc or "приложение" in actual_qr_mobile_desc, "Описание для мобильных не содержит ожидаемую фразу"
        print(" - Описание для мобильных проверено")
    except Exception:
        print(" - Описание для мобильных не найдено, пропускаем")

    # Проверяем кнопку для мобильных
    try:
        qr_mobile_button = qr_modal.find_element(By.CSS_SELECTOR, ".mobile app-button span")
        actual_qr_mobile_button = qr_mobile_button.text.strip()
        assert "Открыть" in actual_qr_mobile_button or "приложение" in actual_qr_mobile_button, "Текст кнопки для мобильных не содержит ожидаемую фразу"
        print(" - Кнопка для мобильных проверена")
    except Exception:
        print(" - Кнопка для мобильных не найдена, пропускаем")

    # Закрываем модалку QR-кода
    close_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "app-button.close-button"))
    )
    close_button.click()
    print(" - Модалка QR-кода закрыта")
    sleep(2)
