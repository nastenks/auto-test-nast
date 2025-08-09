from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from .utils import wait_for_page_load, generate_test_email
from time import sleep

def register_via_sidebar(driver, email=None, password="1111111"):
    """Полный процесс регистрации через сайдбар"""
    if not email:
        email = generate_test_email()
    
    print("Регистрация нового пользователя")
    
    # Клик по "Разблокировать лекции"
    sidebar_menu = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.TAG_NAME, "app-side-menu"))
    )
    sidebar_menu.find_element(
        By.XPATH, ".//*[contains(text(), 'Разблокировать лекции')]"
    ).click()
    sleep(1)
    
    # Заполнение формы
    WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-sign"))
    )
    
    email_input = driver.find_element(
        By.XPATH, "//input[@type='text' and contains(@class, 'input')]")
    email_input.send_keys(email)
    
    password_input = driver.find_element(
        By.XPATH, "//input[@type='password' and contains(@class, 'input')]")
    password_input.send_keys(password)
    sleep(1)
    
    # Подтверждение регистрации
    submit_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((
            By.XPATH, "//button//span[contains(text(), 'Зарегистрироваться')]"
        ))
    )
    submit_button.click()
    
    wait_for_page_load(driver)
    WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-finances"))
    )
    
    print(f"Регистрация завершена для {email}")
    return email  # Возвращаем email для использования в тесте