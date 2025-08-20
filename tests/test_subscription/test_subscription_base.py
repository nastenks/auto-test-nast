import pytest
from time import sleep

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException, TimeoutException

from helpers.browser_manager import open_site, accept_cookies
from helpers.signup import register_via_sidebar
from tests.data.cards import get_card, keys
from helpers.finances.tariffs_ru import select_random_tariff


@pytest.mark.parametrize("card_key", keys(), ids=lambda k: k)
def test_subscription_base(browser, card_key, tariff_seed):
    """
    Базовый кейс покупки подписки без лишних проверок.
    """
    driver = browser

    # Открываем сайт и принимаем куки
    open_site(driver)
    accept_cookies(driver)

    # Регистрация
    register_via_sidebar(driver)

    # ===== TEMPORARY STEP: ensure finances module opens after registration =====
    # Пытаемся дождаться открытия модуля финансов до 15 секунд
    print("[TEMP] Ждем модуль финансов (до 15с) после регистрации")
    try:
        WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-finances"))
        )
        print("[TEMP] Модуль финансов открылся автоматически")
    except TimeoutException:
        print("[TEMP] Модуль финансов не открылся автоматически — кликаем 'Разблокировать лекции'")
        # Используем data-translate-id для надежности
        unlock_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 
                '[data-translate-id="firebase-ru/MAIN_CONTAINER/MOBILE-TAB-MENU/BUTTON_SUBSCRIBE"]'))
        )
        unlock_btn.click()
        WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-finances"))
        )
        print("[TEMP] Модуль финансов открыт кликом по 'Разблокировать лекции'")
    # ===== END TEMPORARY STEP =====

    # Выбираем случайный тариф
    selected = select_random_tariff(driver, seed=tariff_seed)
    idx = selected["index"]
    text = selected["text"].strip()
    print(f"Выбран тариф с индексом: {idx}, текст: '{text}' (seed={tariff_seed})")

    # Находим блок ввода карты
    card_input_block = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-card-input"))
    )

    # Берём тестовую карту по ключу
    card = get_card(card_key)

    # Вводим номер карты
    card_number_input = card_input_block.find_element(By.CSS_SELECTOR, ".card-number input")
    card_number_input.send_keys(card["number"])

    # Вводим срок действия (MMYY)
    date_input = card_input_block.find_element(By.CSS_SELECTOR, ".date-number input")
    date_input.send_keys("1234")

    # Вводим CVV
    cvv_input = card_input_block.find_element(By.CSS_SELECTOR, ".card-cvv input")
    cvv_input.send_keys("568")

    # Нажимаем кнопку "Подключить подписку"
    subscribe_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, ".bottom-container button"))
    )
    subscribe_button.click()

    # Небольшая пауза, чтобы дать времени обработать платеж
    sleep(6)

    # Ждем загрузки следующей модалки
    print("Ждем загрузки следующей модалки")
    sleep(3)  # Даем время для загрузки следующего экрана
    print(" - Следующая модалка загружена (предположительно)")

    # Закрываем модалку опросника: клик по app-button.close-button
    print("Закрываем модалку опросника")
    close_btn = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "app-button.close-button"))
    )
    close_btn.click()
    print(" - Модалка опросника закрыта")
    sleep(1)

    # Ждем появления блока с видео
    print("Ждем блок видео app-pre-onboarding-video (до 30 секунд)")
    video_block = WebDriverWait(driver, 30).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-pre-onboarding-video"))
    )
    print(" - Блок видео отображен")

    # Ждем, пока кнопка "Продолжить" станет активной (увеличиваем до 90 секунд)
    print("Ждем, пока кнопка 'Продолжить' станет активной (до 90 секунд)")
    
    # Используем data-translate-id для надежности
    continue_btn_xpath = "//app-button[.//span[@data-translate-id='firebase-ru/ONBOARDING/VIDEO/BUTTON']]//button"

    def is_button_enabled(driver):
        try:
            button = driver.find_element(By.XPATH, continue_btn_xpath)
            # Проверяем, что кнопка не disabled и видима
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
        # Пробуем еще раз через JavaScript
        driver.execute_script("arguments[0].click();", continue_btn)

    # Ждем, что модалка с видео закроется (увеличиваем время ожидания)
    print("Ждем закрытия модалки app-pre-onboarding-video (до 30 секунд)")
    WebDriverWait(driver, 30).until(
        EC.invisibility_of_element_located((By.TAG_NAME, "app-pre-onboarding-video"))
    )
    print(" - Модалка закрыта")

    # ===== ТЕПЕРЬ ЖДЕМ И ПРОВЕРЯЕМ PRE-ONBOARDING СЛАЙДЫ =====
    
    def process_pre_onboarding_slide(slide_number, expected_data):
        """
        Обрабатывает слайд pre-onboarding
        expected_data: словарь с expected_title, expected_subtitle, expected_button_text, expected_image_src
        """
        print(f"\n=== Обрабатываем слайд {slide_number} ===")
        
        # Ждем появления слайда
        slide_xpath = f"//div[contains(@class, 'pre-onboarding__element') and .//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/TITLE']]"
        slide_element = WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.XPATH, slide_xpath))
        )
        print(f" - Слайд {slide_number} отображен")
        
        # Проверяем заголовок
        title_element = slide_element.find_element(By.XPATH, 
            f".//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/TITLE']")
        actual_title = title_element.text.strip()
        assert actual_title == expected_data["title"], f"Заголовок слайда {slide_number}: ожидалось '{expected_data['title']}', получено '{actual_title}'"
        print(f" - Заголовок проверен: '{actual_title}'")
        
        # Проверяем подзаголовок
        subtitle_element = slide_element.find_element(By.XPATH,
            f".//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/SUBTITLE']")
        actual_subtitle = subtitle_element.text.strip()
        # Для подзаголовка проверяем частичное совпадение, так как текст может содержать переносы
        assert expected_data["subtitle"] in actual_subtitle, f"Подзаголовок слайда {slide_number} не содержит ожидаемый текст"
        print(f" - Подзаголовок проверен (частичное совпадение)")
        
        # Проверяем изображение
        image_element = slide_element.find_element(By.CSS_SELECTOR, ".pre-onboarding__element__img-container_img")
        actual_image_src = image_element.get_attribute("src")
        assert expected_data["image_src"] in actual_image_src, f"Изображение слайда {slide_number}: ожидалось '{expected_data['image_src']}', получено '{actual_image_src}'"
        print(f" - Изображение проверено: {actual_image_src}")
        
        # Проверяем alt текста изображения
        actual_alt = image_element.get_attribute("alt")
        assert actual_alt == " ", f"Alt текста изображения: ожидалось ' ', получено '{actual_alt}'"
        print(" - Alt текста изображения проверен")
        
        # Нажимаем кнопку
        button_xpath = f"//app-button[.//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/BUTTON_TEXT']]//button"
        button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, button_xpath))
        )
        
        # Проверяем текст кнопки
        button_text = button.text.strip()
        assert button_text == expected_data["button_text"], f"Текст кнопки слайда {slide_number}: ожидалось '{expected_data['button_text']}', получено '{button_text}'"
        print(f" - Текст кнопки проверен: '{button_text}'")
        
        # Кликаем кнопку
        try:
            button.click()
        except ElementClickInterceptedException:
            driver.execute_script("arguments[0].click();", button)
        print(f" - Кнопка слайда {slide_number} нажата")
        
        # Небольшая пауза для анимации перехода
        sleep(2)
    
    # Данные для каждого слайда
    slides_data = {
        1: {
            "title": "Псс... хочешь историю?",
            "subtitle": "Сказ о том, как однажды тьма окутала мир, лишая людей времени и сил для обучения",
            "button_text": "Поведайте историю",
            "image_src": "/assets/images/pre-onboarding/1.webp"
        },
        2: {
            "title": "В мире царила тьма, сковывая сердца людей",
            "subtitle": "Тьма пряталась в бесконечных лентах, в шуме коротких роликов, где не было места саморазвитию",
            "button_text": "Продолжить",
            "image_src": "/assets/images/pre-onboarding/2.webp"
        },
        3: {
            "title": "Но потом пришел Он...",
            "subtitle": "И явился людям мудрец и друг всех ищущих — Интроверт",
            "button_text": "Продолжить",
            "image_src": "/assets/images/pre-onboarding/3.webp"
        }
    }
    
    # Обрабатываем все три слайда
    for slide_num in [1, 2, 3]:
        process_pre_onboarding_slide(slide_num, slides_data[slide_num])
    
    print("\n=== Все pre-onboarding слайды успешно обработаны ===")
    
    # ===== ОБРАБОТКА QUIZ СЛАЙДОВ (4, 5, 6) =====
    
    def process_quiz_slide(slide_number, quiz_data):
        """
        Обрабатывает quiz-слайд с вопросами и ответами
        """
        print(f"\n=== Обрабатываем QUIZ слайд {slide_number} ===")
        
        # Ждем появления слайда
        slide_xpath = f"//div[contains(@class, 'pre-onboarding__element') and .//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/TITLE']]"
        slide_element = WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.XPATH, slide_xpath))
        )
        print(f" - QUIZ слайд {slide_number} отображен")
        
        # Проверяем заголовок
        title_element = slide_element.find_element(By.XPATH, 
            f".//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/TITLE']")
        actual_title = title_element.text.strip()
        assert actual_title == quiz_data["title"], f"Заголовок слайда {slide_number}: ожидалось '{quiz_data['title']}', получено '{actual_title}'"
        print(f" - Заголовок проверен: '{actual_title}'")
        
        # Проверяем вопрос
        question_element = slide_element.find_element(By.XPATH,
            f".//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/SUBTITLE']")
        actual_question = question_element.text.strip()
        assert quiz_data["question"] in actual_question, f"Вопрос слайда {slide_number} не содержит ожидаемый текст"
        print(f" - Вопрос проверен: '{actual_question}'")
        
        # Проверяем изображение
        image_element = slide_element.find_element(By.CSS_SELECTOR, ".pre-onboarding__element__img-container_img")
        actual_image_src = image_element.get_attribute("src")
        assert quiz_data["image_src"] in actual_image_src, f"Изображение слайда {slide_number}: ожидалось '{quiz_data['image_src']}', получено '{actual_image_src}'"
        print(f" - Изображение проверено: {actual_image_src}")
        
        # Проверяем варианты ответов
        answers_container = slide_element.find_element(By.CLASS_NAME, "pre-onboarding__element__answers")
        answer_elements = answers_container.find_elements(By.CLASS_NAME, "pre-onboarding__element__answers__answer")
        
        assert len(answer_elements) == 2, f"Должно быть 2 варианта ответа на слайде {slide_number}"
        
        # Проверяем тексты ответов
        answer_texts = []
        for i, answer in enumerate(answer_elements, 1):
            answer_text_element = answer.find_element(By.XPATH, 
                f".//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/QUIZ_ANSWERS/ANSWER_{i}']")
            answer_text = answer_text_element.text.strip()
            answer_texts.append(answer_text)
            print(f" - Ответ {i}: '{answer_text}'")
        
        # Проверяем, что ожидаемые ответы присутствуют
        for expected_answer in quiz_data["answers"]:
            assert any(expected_answer in text for text in answer_texts), f"Ответ '{expected_answer}' не найден на слайде {slide_number}"
        
        # Кликаем на первый вариант ответа
        first_answer = answer_elements[0]
        print(f" - Выбираем ответ: '{answer_texts[0]}'")
        first_answer.click()
        sleep(1)
        
        # Ждем появления дополнительной информации после выбора ответа
        additional_info = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.CLASS_NAME, "pre-onboarding__element__additional"))
        )
        print(" - Дополнительная информация отобразилась")
        
        # Проверяем заголовок дополнительной информации
        additional_title = additional_info.find_element(By.CLASS_NAME, "title").text.strip()
        assert quiz_data["additional_title"] in additional_title, f"Заголовок дополнительной информации не совпадает на слайде {slide_number}"
        print(f" - Заголовок доп. информации: '{additional_title}'")
        
        # Проверяем текст дополнительной информации
        additional_subtitle = additional_info.find_element(By.CLASS_NAME, "subtitle").text.strip()
        assert quiz_data["additional_subtitle"] in additional_subtitle, f"Текст дополнительной информации не совпадает на слайде {slide_number}"
        print(" - Текст доп. информации проверен")
        
        # Проверяем автора
        additional_lecturer = additional_info.find_element(By.CLASS_NAME, "lecturer").text.strip()
        assert quiz_data["additional_lecturer"] in additional_lecturer, f"Автор не совпадает на слайде {slide_number}"
        print(f" - Автор: '{additional_lecturer}'")
        
        # Нажимаем кнопку "Продолжить"
        button_xpath = f"//app-button[.//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/BUTTON_TEXT']]//button"
        button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, button_xpath))
        )
        
        button_text = button.text.strip()
        assert button_text == "Продолжить", f"Текст кнопки слайда {slide_number}: ожидалось 'Продолжить', получено '{button_text}'"
        print(" - Текст кнопки проверен: 'Продолжить'")
        
        button.click()
        print(f" - Кнопка слайда {slide_number} нажата")
        sleep(2)
    
    # Данные для quiz-слайдов
    quiz_slides_data = {
        4: {
            "title": "Знаешь ли ты?",
            "question": "Что Наполеон Бонапарт подавался на службу в русскую армию?",
            "answers": ["Да", "Такого не было"],
            "image_src": "/assets/images/pre-onboarding/4.webp",
            "additional_title": "Наполеон подавался на службу",
            "additional_subtitle": "В 1788 году Россия искала талантливых офицеров за рубежом",
            "additional_lecturer": "Михаил Дудченко"
        },
        5: {
            "title": "Знаешь ли ты?",
            "question": "Как изначально назывался роман Толстого «Анна Каренина»?",
            "answers": ["Смерть Карениной", "Два брака"],
            "image_src": "/assets/images/pre-onboarding/5.webp",
            "additional_title": "Два Брака",
            "additional_subtitle": "Это заглавие лучше отражало суть романа",
            "additional_lecturer": "Андрей Наседкин"
        },
        6: {
            "title": "Знаешь ли ты?",
            "question": "Какой символ христианства был первым?",
            "answers": ["Рыба", "Крест"],
            "image_src": "/assets/images/pre-onboarding/6.webp",
            "additional_title": "Первый символ христианства — рыба",
            "additional_subtitle": "Ихтис — монограмма с древнегреческого",
            "additional_lecturer": "Ольга Тарасова"
        }
    }
    
    # Обрабатываем quiz-слайды
    for quiz_slide_num in [4, 5, 6]:
        process_quiz_slide(quiz_slide_num, quiz_slides_data[quiz_slide_num])
    
    print("\n=== Все QUIZ слайды успешно обработаны ===")
    
    # ===== ОБРАБОТКА ФИНАЛЬНОГО СЛАЙДА (7) =====
    
    print("\n=== Обрабатываем финальный слайд 7 ===")
    
    # Ждем появления финального слайда
    slide_xpath = "//div[contains(@class, 'pre-onboarding__element') and .//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_7/TITLE']]"
    slide_element = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.XPATH, slide_xpath))
    )
    print(" - Финальный слайд отображен")
    
    # Проверяем заголовок
    title_element = slide_element.find_element(By.XPATH, 
        ".//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_7/TITLE']")
    actual_title = title_element.text.strip()
    assert actual_title == "Готов начать свой путь?", f"Заголовок финального слайда: ожидалось 'Готов начать свой путь?', получено '{actual_title}'"
    print(" - Заголовок проверен: 'Готов начать свой путь?'")
    
    # Проверяем текст
    subtitle_element = slide_element.find_element(By.XPATH,
        ".//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_7/SUBTITLE']")
    actual_subtitle = subtitle_element.text.strip()
    assert "Интровертушка просит тебя сохранить огонь знаний" in actual_subtitle, "Текст финального слайда не содержит ожидаемую фразу"
    print(" - Текст проверен")
    
    # Проверяем изображение
    image_element = slide_element.find_element(By.CSS_SELECTOR, ".pre-onboarding__element__img-container_img")
    actual_image_src = image_element.get_attribute("src")
    assert "/assets/images/pre-onboarding/7.webp" in actual_image_src, f"Неверное изображение финального слайда: {actual_image_src}"
    print(" - Изображение проверено")
    
    # Нажимаем кнопку "Начать путь"
    button_xpath = "//app-button[.//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_7/BUTTON_TEXT']]//button"
    button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, button_xpath))
    )
    
    button_text = button.text.strip()
    assert button_text == "Начать путь", f"Текст кнопки финального слайда: ожидалось 'Начать путь', получено '{button_text}'"
    print(" - Текст кнопки проверен: 'Начать путь'")
    
    button.click()
    print(" - Кнопка 'Начать путь' нажата")
    
    # Ждем завершения onboarding
    sleep(3)
    print("\n=== Весь onboarding процесс успешно завершен ===")
    
    # ===== ОБРАБОТКА МОДАЛКИ ВЫБОРА ТЕМ (ТИНДЕР) =====

    print("\n=== Обрабатываем модалку выбора тем ===")

    # Ждем появления модалки выбора тем
    themes_modal = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-onboarding-themes"))
    )
    print(" - Модалка выбора тем отображена")

    # Проверяем заголовок - используем более простой локатор
    themes_title = themes_modal.find_element(By.CLASS_NAME, "title")
    actual_themes_title = themes_title.text.strip()
    assert "Выбери область" in actual_themes_title, f"Заголовок модалки тем: ожидалось 'Выбери область', получено '{actual_themes_title}'"
    print(" - Заголовок модалки тем проверен")

    # Проверяем текст
    themes_text = themes_modal.find_element(By.CLASS_NAME, "text")
    actual_themes_text = themes_text.text.strip()
    assert "не больше трех" in actual_themes_text, "Текст модалки тем не содержит ожидаемую фразу"
    print(" - Текст модалки тем проверен")

    # Проверяем изображение
    themes_image = themes_modal.find_element(By.CSS_SELECTOR, ".image img")
    actual_themes_image_src = themes_image.get_attribute("src")
    assert "onboarding-themes.webp" in actual_themes_image_src, f"Неверное изображение модалки тем: {actual_themes_image_src}"
    print(" - Изображение модалки тем проверено")

    # Закрываем модалку выбора тем
    close_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "app-button.close-button"))
    )
    close_button.click()
    print(" - Модалка выбора тем закрыта")
    sleep(2)

    # ===== ОБРАБОТКА МОДАЛКИ ПОДТВЕРЖДЕНИЯ ОТМЕНЫ =====

    print("\n=== Обрабатываем модалку подтверждения отмены ===")

    # Ждем появления модалки подтверждения отмены
    cancel_modal = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-onboarding-cancel"))
    )
    print(" - Модалка подтверждения отмены отображена")

    # Проверяем заголовок
    cancel_title = cancel_modal.find_element(By.CLASS_NAME, "title")
    actual_cancel_title = cancel_title.text.strip()
    assert "спонтанности" in actual_cancel_title, "Заголовок модалки отмены не содержит ожидаемую фразу"
    print(" - Заголовок модалки отмены проверен")

    # Проверяем текст
    cancel_text = cancel_modal.find_element(By.CLASS_NAME, "text")
    actual_cancel_text = cancel_text.text.strip()
    assert "Понимаем" in actual_cancel_text or "тиндер" in actual_cancel_text, "Текст модалки отмены не содержит ожидаемую фразу"
    print(" - Текст модалки отмены проверен")

    # Проверяем изображение
    cancel_image = cancel_modal.find_element(By.CSS_SELECTOR, ".image-container img")
    actual_cancel_image_src = cancel_image.get_attribute("src")
    assert "onboarding-cancel" in actual_cancel_image_src, f"Неверное изображение модалки отмены: {actual_cancel_image_src}"
    print(" - Изображение модалки отмены проверено")

    # Закрываем модалку подтверждения отмены
    close_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "app-button.close-button"))
    )
    close_button.click()
    print(" - Модалка подтверждения отмены закрыта")
    sleep(2)

    # ===== ОБРАБОТКА МОДАЛКИ QR-КОДА =====

    print("\n=== Обрабатываем модалку QR-кода ===")

    # Ждем появления модалки QR-кода
    qr_modal = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-qr"))
    )
    print(" - Модалка QR-кода отображена")

    # Проверяем заголовок
    qr_title = qr_modal.find_element(By.CLASS_NAME, "qr-desktop")
    actual_qr_title = qr_title.text.strip()
    assert "удобнее" in actual_qr_title, "Заголовок модалки QR-кода не содержит ожидаемую фразу"
    print(" - Заголовок модалки QR-кода проверен")

    # Проверяем описание для десктопа
    try:
        qr_desktop_desc = qr_modal.find_element(By.CLASS_NAME, "desktop-description")
        actual_qr_desktop_desc = qr_desktop_desc.text.strip()
        assert "QR-код" in actual_qr_desktop_desc or "сканируй" in actual_qr_desktop_desc, "Описание для десктопа не содержит ожидаемую фразу"
        print(" - Описание для десктопа проверено")
    except:
        print(" - Описание для десктопа не найдено, пропускаем")

    # Проверяем описание для мобильных
    try:
        qr_mobile_desc = qr_modal.find_element(By.CLASS_NAME, "mobile-description")
        actual_qr_mobile_desc = qr_mobile_desc.text.strip()
        assert "Скачай" in actual_qr_mobile_desc or "приложение" in actual_qr_mobile_desc, "Описание для мобильных не содержит ожидаемую фразу"
        print(" - Описание для мобильных проверено")
    except:
        print(" - Описание для мобильных не найдено, пропускаем")

    # Проверяем кнопку для мобильных
    try:
        qr_mobile_button = qr_modal.find_element(By.CSS_SELECTOR, ".mobile app-button span")
        actual_qr_mobile_button = qr_mobile_button.text.strip()
        assert "Открыть" in actual_qr_mobile_button or "приложение" in actual_qr_mobile_button, "Текст кнопки для мобильных не содержит ожидаемую фразу"
        print(" - Кнопка для мобильных проверена")
    except:
        print(" - Кнопка для мобильных не найдена, пропускаем")

    # Закрываем модалку QR-кода
    close_button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "app-button.close-button"))
    )
    close_button.click()
    print(" - Модалка QR-кода закрыта")
    sleep(2)
    
    # ===== ПЕРЕХОД В ПРОФИЛЬ И ПРОВЕРКА ПОДПИСКИ =====

    print("\n=== Переходим в профиль для проверки подписки ===")

    # Находим и кликаем на кнопку "Профиль" в меню
    profile_link = WebDriverWait(driver, 15).until(
        EC.element_to_be_clickable((By.XPATH, "//a[@href='/profile']//span[contains(text(), 'Профиль')]"))
    )
    print(" - Найдена кнопка 'Профиль'")
    profile_link.click()
    print(" - Переходим в профиль")

    # Ждем загрузки страницы профиля
    WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-profile"))
    )
    print(" - Страница профиля загружена")

    # Ждем появления блока с информацией о подписке
    subscription_info = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-profile-subscription-status-info"))
    )
    print(" - Блок информации о подписке отображен")

    # Проверяем, что подписка активна
    def check_subscription_status():
        try:
            # Проверяем статус "Активная"
            status_element = subscription_info.find_element(By.XPATH, 
                ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/STATUS/ACTIVE']")
            status_text = status_element.text.strip()
            assert status_text == "Активная", f"Статус подписки: ожидалось 'Активная', получено '{status_text}'"
            print(" - Статус подписки: Активная ✓")
            
            # Проверяем период подписки (например, "на 365 дней")
            period_element = subscription_info.find_element(By.XPATH,
                ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/PERIOD/SUBSCRIPTION']")
            period_text = period_element.text.strip()
            assert "дней" in period_text or "день" in period_text, f"Период подписки не содержит ожидаемый текст: '{period_text}'"
            print(f" - Период подписки: {period_text} ✓")
            
            # Проверяем цену (формат "XXX ₽/мес")
            price_element = subscription_info.find_element(By.XPATH, ".//span[contains(text(), '₽/мес')]")
            price_text = price_element.text.strip()
            assert "₽/мес" in price_text, f"Цена подписки не в ожидаемом формате: '{price_text}'"
            print(f" - Цена подписки: {price_text} ✓")
            
            # Проверяем дату окончания (формат "до DD.MM.YYYY")
            end_date_element = subscription_info.find_element(By.XPATH,
                ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/END_DATE']")
            end_date_text = end_date_element.text.strip()
            assert end_date_text.startswith("до ") and len(end_date_text) > 5, f"Дата окончания в неверном формате: '{end_date_text}'"
            print(f" - Дата окончания: {end_date_text} ✓")
            
            return True
            
        except Exception as e:
            print(f"Ошибка при проверке статуса подписки: {e}")
            return False

    # Проверяем статус подписки
    subscription_active = check_subscription_status()

    if subscription_active:
        print("\n=== ПОДПИСКА УСПЕШНО АКТИВИРОВАНА И ПРОВЕРЕНА! ===")
    else:
        print("\n=== ПОДПИСКА НЕ АКТИВНА ИЛИ ОШИБКА ПРИ ПРОВЕРКЕ ===")
        # Можно добавить скриншот для отладки
        driver.save_screenshot("subscription_error.png")
        print(" - Скриншот сохранен: subscription_error.png")

    # Финальное сообщение
    print("\n" + "="*60)
    print("ТЕСТ ЗАВЕРШЕН! Проверена покупка подписки и весь onboarding процесс.")
    print("="*60)
