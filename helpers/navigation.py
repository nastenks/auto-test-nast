from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def go_to_profile(driver, timeout: int = 15) -> None:
    """
    Открывает страницу профиля через главное меню и дожидается загрузки.

    :param driver: Selenium WebDriver
    :param timeout: Таймаут ожиданий, секунды
    :return: None
    """
    # Находим и кликаем на кнопку "Профиль" в меню
    profile_link = WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((By.XPATH, "//a[@href='/profile']//span[contains(text(), 'Профиль')]"))
    )
    profile_link.click()

    # Ждем загрузки страницы профиля
    WebDriverWait(driver, timeout).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-profile-page"))
    )
