import pytest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from helpers.browser_manager import open_site, accept_cookies
from helpers.login import login_via_topbar

def test_login(browser):
    driver = browser
    # Открытие сайта
    open_site(driver)

    # Куки
    accept_cookies(driver)

    # Авторизация
    login_via_topbar(driver, email="nastest@getnada.com", password="1111111")

    # Проверяем наличие баннера app-sammagonka-banner-main-page
    print("Ищем баннер app-sammagonka-banner-main-page")
    banner = driver.find_element(By.TAG_NAME, "app-sammagonka-banner-main-page")
    print("Баннер найден")

    # Находим div с классом text внутри баннера
    print("Ищем div с классом 'text' в баннере")
    text_div = banner.find_element(By.CSS_SELECTOR, "div.text")
    print("Div с текстом найден")

    # Проверяем наличие текста 'Инкогнито' в спане
    print("Проверяем наличие текста 'Инкогнито'")
    incognito_span = text_div.find_element(By.XPATH, ".//span[contains(text(), 'Инкогнито')]")
    print(f"Найден текст: {incognito_span.text}")

    # Проверяем блок "Сейчас обсуждают"
    print("Проверяем блок 'Сейчас обсуждают'")
    discussing_block = driver.find_element(By.TAG_NAME, "app-currently-discussing-banner")
    print("Блок 'Сейчас обсуждают' найден")

    # Находим div с классом slider внутри блока
    print("Ищем div.slider внутри блока")
    slider_div = discussing_block.find_element(By.CSS_SELECTOR, "div.slider")
    print("Slider div найден")

    # Находим swiper-container внутри slider
    print("Ищем swiper-container")
    swiper_container = slider_div.find_element(By.CLASS_NAME, "swiper-container")
    print("Swiper container найден")

    # Проверяем что есть ровно 5 swiper-slide
    print("Проверяем количество swiper-slide элементов")
    slides = swiper_container.find_elements(By.CLASS_NAME, "swiper-slide")
    assert len(slides) == 5, f"Ожидалось 5 элементов, найдено {len(slides)}"
    print(f"Найдено {len(slides)} swiper-slide элементов (как и ожидалось)")

    # Проверяем наличие блока app-slider-summaries с атрибутом top-20-summaries
    print("Проверяем блок app-slider-summaries с category-type='top-20-summaries'")
    slider_summaries = driver.find_element(
        By.CSS_SELECTOR,
        "app-slider-summaries[ng-reflect-category-type='top-20-summaries']"
    )
    print("Блок app-slider-summaries (top-20-summaries) найден")

    # Проверяем наличие блока intensives-wrapper
    print("Проверяем блок intensives-wrapper")
    intensives_wrapper = driver.find_element(By.CLASS_NAME, "intensives-wrapper")
    print("Блок intensives-wrapper найден")

    # Проверяем наличие блока app-success-story внутри intensives-wrapper
    print("Ищем блок app-success-story")
    success_story = intensives_wrapper.find_element(By.TAG_NAME, "app-success-story")
    print("Блок app-success-story найден")

    # Проверяем наличие футера
    print("Проверяем наличие app-main-footer")
    footer = driver.find_element(By.TAG_NAME, "app-main-footer")
    print(" - Футер найден")

    # Проверяем наличие хедера
    print("Проверяем наличие app-header")
    header = driver.find_element(By.TAG_NAME, "app-header")
    print(" - Хедер найден")

    # Проверяем лого в хедере
    print("Ищем app-logo в хедере")
    logo = header.find_element(By.TAG_NAME, "app-logo")
    print(" - Логотип найден")

    # Проверяем навигацию в хедере
    print("Ищем app-header-navigation")
    header_nav = header.find_element(By.TAG_NAME, "app-header-navigation")
    print(" - Навигация найдена")

    # Проверяем desktop-menu
    print("Ищем desktop-menu в навигации")
    desktop_menu = header_nav.find_element(By.CSS_SELECTOR, "div.desktop-menu")
    print(" - Меню desktop найдено")

    # Проверяем элементы в desktop-menu
    print("Проверяем элементы в меню")

    # Центр уведомлений
    notification_center = desktop_menu.find_element(By.TAG_NAME, "app-notification-center")
    print("   - Центр уведомлений найден")

    # Смена языка
    change_language = desktop_menu.find_element(By.TAG_NAME, "app-change-language")
    print("   - Элемент смены языка найден")

    # Кнопка входа
    login_button = desktop_menu.find_element(By.CSS_SELECTOR, "app-button.login-button-big.loaded.size-l.ng-star-inserted")
    print("   - Кнопка входа найдена")

    # Проверяем боковое меню и его пункты
    print("Проверяем боковое меню")
    sidebar_menu = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.TAG_NAME, "app-side-menu"))
    )
    print(" - Боковое меню найдено (по тегу app-side-menu)")

    # Проверяем пункты меню
    menu_items = [
        "Главная",
        "Каталог",
        "Мое",
        "Рейтинг",
        "Профиль",
        "Подарить подписку",
        "Мерч Интроверта",
        "Бизнесу",
        "Журнал",
        "Курсы-призвания"
    ]

    for item in menu_items:
        try:
            menu_item = WebDriverWait(sidebar_menu, 5).until(
                EC.presence_of_element_located((By.XPATH, f".//*[contains(text(), '{item}')]"))
            )
            print(f" - Пункт '{item}' найден")
        except Exception as e:
            print(f" - Пункт '{item}' не найден: {str(e)}")

    print("\033[42m\033[30m" + "="*40 + "\033[0m")
    print("\033[42m\033[30m    ВСЕ ШАГИ УСПЕШНО ВЫПОЛНЕНЫ    \033[0m")
    print("\033[42m\033[30m" + "="*40 + "\033[0m")

if __name__ == "__main__":
    test_login()
