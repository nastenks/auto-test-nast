from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from time import sleep


def skip_tinder_modal(driver):
    """
    Обрабатывает модалку тиндера (выбора тем):
      - ждет появления app-onboarding-themes
      - проверяет заголовок, текст, изображение
      - закрывает модалку через крестик (app-button.close-button)
    """
    print("\n=== Обрабатываем модалку тиндера ===")

    # Ждем появления модалки тиндера
    themes_modal = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-onboarding-themes"))
    )
    print(" - Модалка тиндера отображена")

    # Проверяем заголовок
    themes_title = themes_modal.find_element(By.CLASS_NAME, "title")
    actual_themes_title = themes_title.text.strip()
    assert "Выбери область" in actual_themes_title, (
        f"Заголовок модалки тиндера: ожидалось 'Выбери область', получено '{actual_themes_title}'"
    )
    print(" - Заголовок модалки тиндера проверен")

    # Проверяем текст
    themes_text = themes_modal.find_element(By.CLASS_NAME, "text")
    actual_themes_text = themes_text.text.strip()
    assert "не больше трех" in actual_themes_text, (
        "Текст модалки тиндера не содержит ожидаемую фразу"
    )
    print(" - Текст модалки тиндера проверен")

    # Проверяем изображение
    themes_image = themes_modal.find_element(By.CSS_SELECTOR, ".image img")
    actual_themes_image_src = themes_image.get_attribute("src")
    assert "onboarding-themes.webp" in actual_themes_image_src, (
        f"Неверное изображение модалки тиндера: {actual_themes_image_src}"
    )
    print(" - Изображение модалки тиндера проверено")

    # Закрываем модалку тиндера
    close_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "app-button.close-button"))
    )
    close_button.click()
    print(" - Модалка тиндера закрыта")


def handle_tinder_cancel_modal(driver):
    """
    Обрабатывает модалку подтверждения отмены тиндера:
      - ждёт появления app-onboarding-cancel
      - проверяет заголовок, текст, изображение
      - закрывает модалку через крестик (app-button.close-button)
      - ждёт 2 секунды после закрытия
    """
    print("\n=== Обрабатываем модалку подтверждения отмены тиндера ===")

    # Ждем появления модалки подтверждения отмены
    cancel_modal = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-onboarding-cancel"))
    )
    print(" - Модалка подтверждения отмены отображена")

    # Проверяем заголовок
    cancel_title = cancel_modal.find_element(By.CLASS_NAME, "title")
    actual_cancel_title = cancel_title.text.strip()
    assert "спонтанности" in actual_cancel_title, (
        "Заголовок модалки отмены не содержит ожидаемую фразу"
    )
    print(" - Заголовок модалки отмены проверен")

    # Проверяем текст
    cancel_text = cancel_modal.find_element(By.CLASS_NAME, "text")
    actual_cancel_text = cancel_text.text.strip()
    assert "Понимаем" in actual_cancel_text or "тиндер" in actual_cancel_text, (
        "Текст модалки отмены не содержит ожидаемую фразу"
    )
    print(" - Текст модалки отмены проверен")

    # Проверяем изображение
    cancel_image = cancel_modal.find_element(By.CSS_SELECTOR, ".image-container img")
    actual_cancel_image_src = cancel_image.get_attribute("src")
    assert "onboarding-cancel" in actual_cancel_image_src, (
        f"Неверное изображение модалки отмены: {actual_cancel_image_src}"
    )
    print(" - Изображение модалки отмены проверено")

    # Закрываем модалку подтверждения отмены
    close_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "app-button.close-button"))
    )
    close_button.click()
    print(" - Модалка подтверждения отмены закрыта")
    sleep(2)
