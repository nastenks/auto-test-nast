from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from time import sleep

def handle_3ds_authentication(driver):
    """
    Обрабатывает процесс 3DS аутентификации
    :param driver: экземпляр WebDriver
    """
    print("\n=== Обработка 3DS аутентификации ===")
    
    # Ожидаем и обрабатываем 3DS страницу
    WebDriverWait(driver, 20).until(lambda d: "acs.cloudpayments.ru" in d.current_url)
    print(" - Страница 3DS аутентификации загружена")
    
    success_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Успех')]"))
    )
    success_button.click()
    print(" - Нажата кнопка 'Успех'")
    sleep(2)
    
    # Ожидаем и обрабатываем промежуточную страницу
    WebDriverWait(driver, 20).until(lambda d: "payments.develop.svc.cluster.local" in d.current_url)
    print(" - Промежуточная страница загружена")
    
    # Находим и нажимаем кнопку "Все равно отправить"
    proceed_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Все равно отправить')]"))
    )
    driver.execute_script("arguments[0].click();", proceed_button)
    print(" - Кнопка 'Все равно отправить' нажата")
    
    # Ожидаем завершения процесса
    sleep(5)
    print(f" - Текущий URL: {driver.current_url}")
    
    # Если застряли на платежной странице - обновляем
    if "payments.develop.svc.cluster.local" in driver.current_url:
        print(" - Обновляем страницу...")
        driver.refresh()
        sleep(3)
    
    return driver
