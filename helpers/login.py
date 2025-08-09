from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from .utils import wait_for_page_load
from time import sleep

def login_via_topbar(driver, email, password):

    print("Авторизация пользователя")

    # Кликаем на кнопку "Войти" в шапке сайта
    print("Кликаем на кнопку 'Войти'")
    login_button = driver.find_element(
        By.XPATH,
        "//button//span[contains(@data-translate-id, 'MAIN_HEADER/LOG_IN')]"
    )
    login_button.click()
    print("Клик на кнопку 'Войти' выполнен")

    # Ждем открытия модального окна авторизации
    print("Ожидаем открытия модального окна авторизации")
    WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-sign"))
    )
    print("Модальное окно авторизации открыто")
    sleep(1)

    # Вводим email в поле ввода
    print("Вводим email")
    email_input = driver.find_element(
        By.XPATH,
        "//input[@type='text' and contains(@class, 'input')]"
    )
    email_input.send_keys(email)
    print("Email введен")

    # Вводим пароль в поле ввода
    print("Вводим пароль")
    password_input = driver.find_element(
        By.XPATH,
        "//input[@type='password' and contains(@class, 'input')]"
    )
    password_input.send_keys(password)
    print("Пароль введен")
    sleep(1)

    # Нажимаем кнопку "Войти" в форме авторизации
    print("Нажимаем кнопку 'Войти' в форме")
    submit_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//button//span[contains(@data-translate-id, 'AUTH/SIGN_IN/BUTTON')]"
        ))
    )
    submit_button.click()
    print("Клик на кнопку 'Войти' в форме выполнен")
    sleep(1)

    # Ждем загрузки страницы после авторизации
    print("Шаг 10: Ожидаем загрузки страницы после авторизации")
    wait_for_page_load(driver)
    sleep(1)

    print(f"Авторизация завершена для {email}")
    return email  # Возвращаем email для использования в тесте