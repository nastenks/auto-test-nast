from time import sleep
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException


def skip_pre_onboarding_video(driver):
    """
    Пропускает модалку pre-onboarding видео:
    - ждет появления модалки app-pre-onboarding-video
    - ждет, пока кнопка "Продолжить" станет активной
    - кликает по кнопке (с JS-фоллбеком)
    - ждет закрытия модалки
    """
    # Ждем появления блока с видео
    print("Ждем блок видео app-pre-onboarding-video (до 30 секунд)")
    WebDriverWait(driver, 30).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-pre-onboarding-video"))
    )
    print(" - Блок видео отображен")

    # Локатор кнопки "Продолжить" через translate-id
    continue_btn_xpath = "//app-button[.//span[@data-translate-id='firebase-ru/ONBOARDING/VIDEO/BUTTON']]//button"

    def is_button_enabled(_driver):
        try:
            button = _driver.find_element(By.XPATH, continue_btn_xpath)
            is_enabled = button.is_enabled() and button.is_displayed()
            if is_enabled:
                print(" - Кнопка 'Продолжить' стала активной!")
            return is_enabled
        except Exception as e:
            print(f" - Кнопка еще не найдена или не активна: {e}")
            return False

    # Ждем, пока кнопка станет активной (90 секунд)
    WebDriverWait(driver, 90, poll_frequency=2).until(is_button_enabled)

    # Находим и кликаем кнопку
    continue_btn = driver.find_element(By.XPATH, continue_btn_xpath)
    print(" - Кнопка активна, нажимаем")

    try:
        # Прокручиваем к кнопке для уверенности
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", continue_btn)
        sleep(1)
        continue_btn.click()
    except ElementClickInterceptedException:
        driver.execute_script("arguments[0].click();", continue_btn)
    except Exception as e:
        print(f"Ошибка при клике на кнопку: {e}")
        driver.execute_script("arguments[0].click();", continue_btn)

    # Ждем, что модалка с видео закроется
    print("Ждем закрытия модалки app-pre-onboarding-video (до 30 секунд)")
    WebDriverWait(driver, 30).until(
        EC.invisibility_of_element_located((By.TAG_NAME, "app-pre-onboarding-video"))
    )
    print(" - Модалка закрыта")
