import pytest
from selenium import webdriver
import datetime
import os
import re
import platform
import sys
import allure
import selenium
from selenium.webdriver.chrome.options import Options

@pytest.fixture
def browser():
    # Настройки браузера: в CI используем headless
    options = Options()
    if os.getenv("CI") == "true":
        # Современный headless-режим
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=options)  # или другой браузер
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

            # Также прикладываем скрин в Allure
            try:
                allure.attach(
                    browser.get_screenshot_as_png(),
                    name="screenshot",
                    attachment_type=allure.attachment_type.PNG,
                )
            except Exception as e:
                print(f"[ERROR] Ошибка при прикреплении скриншота в Allure: {e}")

            # Сохранение HTML страницы отключено по требованию


def _print_section(terminalreporter, title, reports):
    if not reports:
        return
    terminalreporter.write_line(f"\n=== {title} ===", bold=True)
    status_map = {"skipped": "скипнули", "handled": "обработали"}
    for rep in reports:
        props = dict(getattr(rep, "user_properties", []) or [])
        summary = props.get("summary")
        terminalreporter.write_line(f"- {rep.nodeid}")
        if not summary:
            terminalreporter.write_line("  (нет данных summary; тест завершился до записи сводки)")
            continue
        purchased_at = summary.get("purchased_at")
        if purchased_at:
            terminalreporter.write_line(f"  Дата покупки: {purchased_at}")
        user = summary.get("user", {})
        email = user.get("email")
        if email:
            terminalreporter.write_line(f"  Email пользователя: {email}")
        subscription = summary.get("subscription", {})
        sub_status = subscription.get("status")
        if sub_status:
            terminalreporter.write_line(f"  Статус подписки: {sub_status}")
        tariff = summary.get("tariff", {})
        card = summary.get("card", {})
        promo = summary.get("promo")
        onboarding = summary.get("onboarding", {})
        quiz_choices = onboarding.get("quiz_choices") or []
        choices_str = "; ".join([f"{c.get('slide')}: {c.get('answer')}" for c in quiz_choices]) if quiz_choices else "—"
        terminalreporter.write_line(f"  Тариф: '{tariff.get('text')}' (index={tariff.get('index')})")
        terminalreporter.write_line(f"  Карта: {card.get('key')} | {card.get('scheme')}")
        terminalreporter.write_line(f"  Промокод: {promo or 'не использовался'}")
        oprosnik = onboarding.get("oprosnik")
        if oprosnik:
            terminalreporter.write_line(f"  Опросник: {status_map.get(oprosnik, oprosnik)}")
        terminalreporter.write_line(f"  Выборы в тестике: {choices_str}")

        # Детали тиндера
        tinder_status = onboarding.get("tinder")
        selected_themes = onboarding.get("selected_themes") or []
        theme_goals = onboarding.get("theme_goals") or {}
        liked_lectures = onboarding.get("liked_lectures") or []

        # Определяем, на каком шаге скипнули
        tinder_step_msg = None
        if tinder_status == "skipped_immediately":
            tinder_step_msg = "скипнут сразу на шаге выбора тем"
        elif tinder_status == "partial":
            tinder_step_msg = "прерван после выбора целей"

        # Формируем строки
        themes_str = ", ".join(selected_themes) if selected_themes else "—"
        goals_pairs = []
        for theme, goals in theme_goals.items():
            goals_text = ", ".join(goals) if goals else "—"
            goals_pairs.append(f"{theme}: {goals_text}")
        goals_str = "; ".join(goals_pairs) if goals_pairs else "—"
        liked_str = "; ".join(liked_lectures) if liked_lectures else "—"

        if tinder_status:
            terminalreporter.write_line(f"  Тиндер: {tinder_status}{(' (' + tinder_step_msg + ')') if tinder_step_msg else ''}")
        terminalreporter.write_line(f"  Тиндер — выбранные темы: {themes_str}")
        terminalreporter.write_line(f"  Тиндер — цели по темам: {goals_str}")
        terminalreporter.write_line(f"  Тиндер — лайкнутые видео: {liked_str}")


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """
    Выводит краткий отчет для успешно прошедших тестов на основе
    записанного в тестах свойства record_property("summary", ...).
    """
    passed_reports = terminalreporter.stats.get("passed", [])
    failed_reports = terminalreporter.stats.get("failed", [])
    _print_section(terminalreporter, "SUMMARY FOR PASSED TESTS", passed_reports)
    _print_section(terminalreporter, "SUMMARY FOR FAILED TESTS", failed_reports)


# Автоматически записываем environment.properties для Allure
@pytest.fixture(scope="session", autouse=True)
def allure_env(request):
    alluredir = request.config.getoption("--alluredir") or "allure-results"
    os.makedirs(alluredir, exist_ok=True)
    props_path = os.path.join(alluredir, "environment.properties")

    try:
        with open(props_path, "w") as f:
            f.write(f"Python={sys.version.split()[0]}\n")
            f.write(f"Platform={platform.platform()}\n")
            f.write(f"Selenium={getattr(selenium, '__version__', 'unknown')}\n")
            f.write(f"Browser={'Chrome Headless' if os.getenv('CI') == 'true' else 'Chrome'}\n")
    except Exception as e:
        print(f"[WARN] Не удалось записать Allure environment.properties: {e}")

    yield
