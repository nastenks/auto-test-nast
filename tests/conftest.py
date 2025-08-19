import pytest
from selenium import webdriver
import datetime
import os

@pytest.fixture
def browser():
    driver = webdriver.Chrome()  # или другой браузер
    yield driver
    # Этот код выполнится после завершения теста
    driver.quit()

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # Этот хук позволяет перехватывать результат выполнения теста
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:  # если тест упал
        browser = item.funcargs.get("browser")  # получаем драйвер из фикстуры
        if browser is not None:
            # Создаем папку для скриншотов, если её нет
            if not os.path.exists("screenshots"):
                os.makedirs("screenshots")
            # Формируем имя файла с датой и временем
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            screenshot_name = f"screenshots/screenshot_{report.nodeid}_{timestamp}.png"
            browser.save_screenshot(screenshot_name)
            print(f"Скриншот сохранен: {screenshot_name}")