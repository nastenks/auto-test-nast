from time import sleep
import random
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException


def run_pre_onboarding_sections(driver):
    """
    Обрабатывает pre-onboarding слайды (1-3) и QUIZ слайды (4-6).
    Внутри определяются служебные функции и выполняются проверки.
    """
    print("\n===== ТЕПЕРЬ ЖДЕМ И ПРОВЕРЯЕМ PRE-ONBOARDING СЛАЙДЫ =====")
    quiz_choices = []

    def process_pre_onboarding_slide(slide_number, expected_data):
        print(f"\n=== Обрабатываем слайд {slide_number} ===")

        # Ждем появления слайда
        slide_xpath = (
            f"//div[contains(@class, 'pre-onboarding__element') and .//span[@data-translate-id="
            f"'firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/TITLE']]"
        )
        slide_element = WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.XPATH, slide_xpath))
        )
        print(f" - Слайд {slide_number} отображен")

        # Проверяем заголовок
        title_element = slide_element.find_element(
            By.XPATH,
            f".//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/TITLE']",
        )
        actual_title = title_element.text.strip()
        assert (
            actual_title == expected_data["title"]
        ), f"Заголовок слайда {slide_number}: ожидалось '{expected_data['title']}', получено '{actual_title}'"
        print(f" - Заголовок проверен: '{actual_title}'")

        # Проверяем подзаголовок
        subtitle_element = slide_element.find_element(
            By.XPATH,
            f".//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/SUBTITLE']",
        )
        actual_subtitle = subtitle_element.text.strip()
        assert (
            expected_data["subtitle"] in actual_subtitle
        ), f"Подзаголовок слайда {slide_number} не содержит ожидаемый текст"
        print(" - Подзаголовок проверен (частичное совпадение)")

        # Проверяем изображение
        image_element = slide_element.find_element(
            By.CSS_SELECTOR, ".pre-onboarding__element__img-container_img"
        )
        actual_image_src = image_element.get_attribute("src")
        assert (
            expected_data["image_src"] in actual_image_src
        ), f"Изображение слайда {slide_number}: ожидалось '{expected_data['image_src']}', получено '{actual_image_src}'"
        print(f" - Изображение проверено: {actual_image_src}")

        # Проверяем alt текста изображения
        actual_alt = image_element.get_attribute("alt")
        assert actual_alt == " ", f"Alt текста изображения: ожидалось ' ', получено '{actual_alt}'"
        print(" - Alt текста изображения проверен")

        # Нажимаем кнопку
        button_xpath = (
            f"//app-button[.//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/BUTTON_TEXT']]//button"
        )
        button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, button_xpath))
        )

        # Проверяем текст кнопки
        button_text = button.text.strip()
        assert (
            button_text == expected_data["button_text"]
        ), f"Текст кнопки слайда {slide_number}: ожидалось '{expected_data['button_text']}', получено '{button_text}'"
        print(f" - Текст кнопки проверен: '{button_text}'")

        # Кликаем кнопку
        try:
            button.click()
        except ElementClickInterceptedException:
            driver.execute_script("arguments[0].click();", button)
        print(f" - Кнопка слайда {slide_number} нажата")

        sleep(2)

    # Данные для первых трех слайдов
    slides_data = {
        1: {
            "title": "Псс... хочешь историю?",
            "subtitle": "Сказ о том, как однажды тьма окутала мир, лишая людей времени и сил для обучения",
            "button_text": "Поведайте историю",
            "image_src": "/assets/images/pre-onboarding/1.webp",
        },
        2: {
            "title": "В мире царила тьма, сковывая сердца людей",
            "subtitle": "Тьма пряталась в бесконечных лентах, в шуме коротких роликов, где не было места саморазвитию",
            "button_text": "Продолжить",
            "image_src": "/assets/images/pre-onboarding/2.webp",
        },
        3: {
            "title": "Но потом пришел Он...",
            "subtitle": "И явился людям мудрец и друг всех ищущих — Интроверт",
            "button_text": "Продолжить",
            "image_src": "/assets/images/pre-onboarding/3.webp",
        },
    }

    for slide_num in [1, 2, 3]:
        process_pre_onboarding_slide(slide_num, slides_data[slide_num])

    print("\n=== Все pre-onboarding слайды успешно обработаны ===")

    # QUIZ блоки 4-6
    def process_quiz_slide(slide_number, quiz_data):
        print(f"\n=== Обрабатываем QUIZ слайд {slide_number} ===")

        slide_xpath = (
            f"//div[contains(@class, 'pre-onboarding__element') and .//span[@data-translate-id="
            f"'firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/TITLE']]"
        )
        slide_element = WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.XPATH, slide_xpath))
        )
        print(f" - QUIZ слайд {slide_number} отображен")

        # Заголовок
        title_element = slide_element.find_element(
            By.XPATH,
            f".//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/TITLE']",
        )
        actual_title = title_element.text.strip()
        assert (
            actual_title == quiz_data["title"]
        ), f"Заголовок слайда {slide_number}: ожидалось '{quiz_data['title']}', получено '{actual_title}'"
        print(f" - Заголовок проверен: '{actual_title}'")

        # Вопрос
        question_element = slide_element.find_element(
            By.XPATH,
            f".//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/SUBTITLE']",
        )
        actual_question = question_element.text.strip()
        assert (
            quiz_data["question"] in actual_question
        ), f"Вопрос слайда {slide_number} не содержит ожидаемый текст"
        print(f" - Вопрос проверен: '{actual_question}'")

        # Изображение
        image_element = slide_element.find_element(
            By.CSS_SELECTOR, ".pre-onboarding__element__img-container_img"
        )
        actual_image_src = image_element.get_attribute("src")
        assert (
            quiz_data["image_src"] in actual_image_src
        ), f"Изображение слайда {slide_number}: ожидалось '{quiz_data['image_src']}', получено '{actual_image_src}'"
        print(f" - Изображение проверено: {actual_image_src}")

        # Варианты ответов
        answers_container = slide_element.find_element(
            By.CLASS_NAME, "pre-onboarding__element__answers"
        )
        answer_elements = answers_container.find_elements(
            By.CLASS_NAME, "pre-onboarding__element__answers__answer"
        )
        assert len(answer_elements) == 2, (
            f"Должно быть 2 варианта ответа на слайде {slide_number}"
        )

        # Тексты ответов
        answer_texts = []
        for i, answer in enumerate(answer_elements, 1):
            answer_text_element = answer.find_element(
                By.XPATH,
                f".//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/QUIZ_ANSWERS/ANSWER_{i}']",
            )
            answer_text = answer_text_element.text.strip()
            answer_texts.append(answer_text)
            print(f" - Ответ {i}: '{answer_text}'")

        for expected_answer in quiz_data["answers"]:
            assert any(
                expected_answer in text for text in answer_texts
            ), f"Ответ '{expected_answer}' не найден на слайде {slide_number}"

        # Кликаем на случайный вариант ответа: первый или второй (если есть)
        select_idx = 0 if len(answer_elements) == 1 else random.randint(0, 1)
        chosen_answer_el = answer_elements[select_idx]
        chosen_answer_text = answer_texts[select_idx]
        print(f" - Выбираем ответ: '{chosen_answer_text}'")
        chosen_answer_el.click()
        # Запоминаем выбранный вариант
        quiz_choices.append({
            "slide": slide_number,
            "answer": chosen_answer_text
        })
        sleep(1)

        # Дополнительная информация
        additional_info = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located(
                (By.CLASS_NAME, "pre-onboarding__element__additional")
            )
        )
        print(" - Дополнительная информация отобразилась")

        # Заголовок, текст, автор
        additional_title = additional_info.find_element(By.CLASS_NAME, "title").text.strip()
        assert (
            quiz_data["additional_title"] in additional_title
        ), "Заголовок дополнительной информации не совпадает"
        print(f" - Заголовок доп. информации: '{additional_title}'")

        additional_subtitle = additional_info.find_element(By.CLASS_NAME, "subtitle").text.strip()
        assert (
            quiz_data["additional_subtitle"] in additional_subtitle
        ), "Текст дополнительной информации не совпадает"
        print(" - Текст доп. информации проверен")

        additional_lecturer = additional_info.find_element(By.CLASS_NAME, "lecturer").text.strip()
        assert (
            quiz_data["additional_lecturer"] in additional_lecturer
        ), "Автор не совпадает"
        print(f" - Автор: '{additional_lecturer}'")

        # Кнопка "Продолжить"
        button_xpath = (
            f"//app-button[.//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_{slide_number}/BUTTON_TEXT']]//button"
        )
        button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, button_xpath))
        )
        button_text = button.text.strip()
        assert (
            button_text == "Продолжить"
        ), f"Текст кнопки слайда {slide_number}: ожидалось 'Продолжить', получено '{button_text}'"
        print(" - Текст кнопки проверен: 'Продолжить'")

        button.click()
        print(f" - Кнопка слайда {slide_number} нажата")
        sleep(2)

    quiz_slides_data = {
        4: {
            "title": "Знаешь ли ты?",
            "question": "Что Наполеон Бонапарт подавался на службу в русскую армию?",
            "answers": ["Да", "Такого не было"],
            "image_src": "/assets/images/pre-onboarding/4.webp",
            "additional_title": "Наполеон подавался на службу",
            "additional_subtitle": "В 1788 году Россия искала талантливых офицеров за рубежом",
            "additional_lecturer": "Михаил Дудченко",
        },
        5: {
            "title": "Знаешь ли ты?",
            "question": "Как изначально назывался роман Толстого «Анна Каренина»?",
            "answers": ["Смерть Карениной", "Два брака"],
            "image_src": "/assets/images/pre-onboarding/5.webp",
            "additional_title": "Два Брака",
            "additional_subtitle": "Это заглавие лучше отражало суть романа",
            "additional_lecturer": "Андрей Наседкин",
        },
        6: {
            "title": "Знаешь ли ты?",
            "question": "Какой символ христианства был первым?",
            "answers": ["Рыба", "Крест"],
            "image_src": "/assets/images/pre-onboarding/6.webp",
            "additional_title": "Первый символ христианства — рыба",
            "additional_subtitle": "Ихтис — монограмма с древнегреческого",
            "additional_lecturer": "Ольга Тарасова",
        },
    }

    for quiz_slide_num in [4, 5, 6]:
        process_quiz_slide(quiz_slide_num, quiz_slides_data[quiz_slide_num])

    print("\n=== Все QUIZ слайды успешно обработаны ===")
    return {"quiz_choices": quiz_choices}


def run_final_slide(driver):
    """
    Обрабатывает финальный слайд (7) pre-onboarding и завершает процесс.
    """
    print("\n=== Обрабатываем финальный слайд 7 ===")

    # Ждём появления финального слайда
    slide_xpath = (
        "//div[contains(@class, 'pre-onboarding__element') and .//span[@data-translate-id="
        "'firebase-ru/PRE_ONBOARDING/SLIDE_7/TITLE']]"
    )
    slide_element = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.XPATH, slide_xpath))
    )
    print(" - Финальный слайд отображён")

    # Проверяем заголовок
    title_element = slide_element.find_element(
        By.XPATH, ".//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_7/TITLE']"
    )
    actual_title = title_element.text.strip()
    assert (
        actual_title == "Готов начать свой путь?"
    ), f"Заголовок финального слайда: ожидалось 'Готов начать свой путь?', получено '{actual_title}'"
    print(" - Заголовок проверен: 'Готов начать свой путь?'")

    # Проверяем текст
    subtitle_element = slide_element.find_element(
        By.XPATH, ".//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_7/SUBTITLE']"
    )
    actual_subtitle = subtitle_element.text.strip()
    assert (
        "Интровертушка просит тебя сохранить огонь знаний" in actual_subtitle
    ), "Текст финального слайда не содержит ожидаемую фразу"
    print(" - Текст проверен")

    # Проверяем изображение
    image_element = slide_element.find_element(
        By.CSS_SELECTOR, ".pre-onboarding__element__img-container_img"
    )
    actual_image_src = image_element.get_attribute("src")
    assert "/assets/images/pre-onboarding/7.webp" in actual_image_src, (
        f"Неверное изображение финального слайда: {actual_image_src}"
    )
    print(" - Изображение проверено")

    # Нажимаем кнопку "Начать путь"
    button_xpath = (
        "//app-button[.//span[@data-translate-id='firebase-ru/PRE_ONBOARDING/SLIDE_7/BUTTON_TEXT']]//button"
    )
    button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, button_xpath))
    )

    button_text = button.text.strip()
    assert (
        button_text == "Начать путь"
    ), f"Текст кнопки финального слайда: ожидалось 'Начать путь', получено '{button_text}'"
    print(" - Текст кнопки проверен: 'Начать путь'")

    button.click()
    print(" - Кнопка 'Начать путь' нажата")

    # Ждём завершения onboarding
    sleep(3)
    print("\n=== Весь onboarding процесс успешно завершён ===")
