import pytest
from selenium import webdriver
import datetime
import os
import re

@pytest.fixture
def browser():
    driver = webdriver.Chrome()  # или другой браузер
    yield driver
    # Этот код выполнится после завершения теста
    driver.quit()


def pytest_addoption(parser):
    """
    Регистрируем CLI-опцию для задания seed выбора тарифа.
    Пример использования: pytest --tariff-seed=42
    """
    parser.addoption(
        "--tariff-seed",
        action="store",
        default=None,
        help="Seed для случайного выбора тарифа (целое число)",
    )


@pytest.fixture
def tariff_seed(request):
    """
    Возвращает seed как int, если он передан через --tariff-seed, иначе None.
    """
    val = request.config.getoption("--tariff-seed")
    if val is None:
        return None
    try:
        return int(val)
    except ValueError:
        pytest.exit("--tariff-seed должен быть целым числом", returncode=2)

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # Этот хук позволяет перехватывать результат выполнения теста
    outcome = yield
    report = outcome.get_result()

    # Делаем скриншот при падении на любой фазе: setup/call/teardown
    if getattr(report, "failed", False):
        browser = item.funcargs.get("browser")  # получаем драйвер из фикстуры
        if browser is not None:
            # Базовая папка для артефактов
            artifacts_dir = os.path.join("screenshots")
            os.makedirs(artifacts_dir, exist_ok=True)

            # Санитизируем nodeid в безопасное имя файла
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            safe_nodeid = re.sub(r"[^A-Za-z0-9_.-]", "_", report.nodeid)
            phase = report.when

            screenshot_path = os.path.join(artifacts_dir, f"screenshot_{safe_nodeid}_{phase}_{timestamp}.png")

            # Пытаемся сохранить скриншот
            try:
                ok = browser.save_screenshot(screenshot_path)
                if ok:
                    print(f"Скриншот сохранен: {screenshot_path}")
                else:
                    print(f"[WARN] Не удалось сохранить скриншот по пути: {screenshot_path}")
            except Exception as e:
                print(f"[ERROR] Ошибка при сохранении скриншота: {e}")

            # Сохранение HTML страницы отключено по требованию