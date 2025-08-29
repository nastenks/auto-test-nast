from time import sleep
import random
import string
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Общие константы для всех опросников
COMMON_MODAL_TAG = 'app-pre-onboarding-source-survey'
NEXT_BUTTON_TEXT = 'Далее'
MIN_OTHER_TEXT_LENGTH = 5  # Минимальная длина текста для варианта "Другое"

def _wait_for_element(driver, locator, timeout=10, parent=None):
    """Универсальная функция ожидания элемента"""
    context = parent or driver
    return WebDriverWait(context, timeout).until(
        EC.presence_of_element_located(locator)
    )

def _wait_for_visible(driver, locator, timeout=10, parent=None):
    """Ожидание видимого элемента"""
    context = parent or driver
    return WebDriverWait(context, timeout).until(
        EC.visibility_of_element_located(locator)
    )

def _get_next_button(driver, survey_modal=None):
    """Универсальный метод для получения кнопки 'Далее'"""
    try:
        # Сначала пробуем найти в контексте модалки, если она передана
        if survey_modal:
            try:
                return survey_modal.find_element(By.XPATH, f".//button[contains(., '{NEXT_BUTTON_TEXT}')]")
            except:
                pass
        
        # Если в модалке не нашли, ищем в общем контексте
        return _wait_for_element(driver, (By.XPATH, f"//button[contains(., '{NEXT_BUTTON_TEXT}')]"))
    except Exception as e:
        print(f"Не удалось найти кнопку 'Далее': {str(e)}")
        raise

def _verify_heading(driver, survey_modal, expected_heading):
    """Проверяет заголовок опросника"""
    print("Проверяем заголовок опросника")
    try:
        heading_el = _wait_for_visible(driver, (By.CSS_SELECTOR, ".heading-18 span"), parent=survey_modal)

        # Явно дожидаемся нужного текста заголовка (иногда контент обновляется с задержкой)
        def _text_matches(d):
            try:
                return heading_el.text == expected_heading
            except Exception:
                return False

        WebDriverWait(survey_modal, 10).until(_text_matches)

        assert heading_el.text == expected_heading, \
            f"Неверный текст заголовка. Ожидалось: '{expected_heading}', получено: '{heading_el.text}'"
        print(f" - Заголовок верный: '{expected_heading}'")
        return heading_el.text  # Возвращаем текст заголовка для последующей проверки
    except Exception as e:
        print(f"Ошибка при проверке заголовка: {str(e)}")
        raise

def _verify_answers_block(driver, survey_modal, expected_answers):
    """Проверяет блок с ответами"""
    print("Проверяем блок answers")
    try:
        answers_block = _wait_for_visible(driver, (By.CLASS_NAME, "answers"), parent=survey_modal)
        answer_items = answers_block.find_elements(By.CLASS_NAME, "answer")
        assert len(answer_items) == len(expected_answers), \
            f"Неверное количество вариантов ответа. Ожидалось: {len(expected_answers)}, получено: {len(answer_items)}"
        print(f" - Блок answers найден, {len(expected_answers)} вариантов ответа")

        print("Проверяем тексты ответов")
        actual_answers = []
        for item in answer_items:
            try:
                text = item.find_element(By.CSS_SELECTOR, ".regular-14 span").text
                actual_answers.append(text)
            except:
                actual_answers.append("")
        
        for expected, actual in zip(expected_answers, actual_answers):
            assert expected == actual, f"Текст ответа не совпадает: ожидалось '{expected}', получено '{actual}'"
        print(" - Все тексты ответов совпадают с ожидаемыми")
        
        return answer_items
    except Exception as e:
        print(f"Ошибка при проверке блока ответов: {str(e)}")
        raise

def _verify_initial_button_state(driver, survey_modal):
    """Проверяет начальное состояние кнопки 'Далее'"""
    print("Проверяем что кнопка 'Далее' неактивна")
    try:
        next_button = _get_next_button(driver, survey_modal)
        assert "state-disabled" in next_button.get_attribute("class"), "Кнопка должна быть неактивной"
        print(" - Кнопка 'Далее' неактивна (корректно)")
        return next_button
    except Exception as e:
        print(f"Ошибка при проверке состояния кнопки: {str(e)}")
        raise

def _test_other_option(driver, survey_modal):
    """Тестирует вариант 'Другое' с текстовым полем"""
    print(" - Тестируем вариант 'Другое'")
    try:
        # Проверяем что появилось текстовое поле
        text_area = _wait_for_visible(driver, (By.CSS_SELECTOR, "app-input textarea"))
        assert text_area.is_displayed() and text_area.is_enabled(), "Поле ввода не отображается или недоступно"
        
        # Получаем кнопку
        next_button = _get_next_button(driver, survey_modal)
        
        # Проверяем что кнопка неактивна при пустом поле
        assert "state-disabled" in next_button.get_attribute("class"), "Кнопка должна быть неактивной при пустом поле"
        print("   - Кнопка неактивна при пустом поле (корректно)")
        
        # Вводим 4 символа - кнопка должна оставаться неактивной
        text_area.send_keys("1234")
        sleep(0.5)
        assert "state-disabled" in next_button.get_attribute("class"), \
            f"Кнопка должна быть неактивной при вводе менее {MIN_OTHER_TEXT_LENGTH} символов"
        print(f"   - Кнопка осталась неактивной после ввода 4 символов (корректно)")
        
        # Вводим 5-й символ - кнопка должна стать активной
        text_area.send_keys("5")
        sleep(0.5)
        assert "state-default" in next_button.get_attribute("class"), \
            f"Кнопка должна стать активной после ввода {MIN_OTHER_TEXT_LENGTH} символов"
        print(f"   - Кнопка стала активной после ввода {MIN_OTHER_TEXT_LENGTH} символов (корректно)")
        
        # Очищаем поле
        text_area.clear()
        sleep(0.5)
    except Exception as e:
        print(f"Ошибка при тестировании варианта 'Другое': {str(e)}")
        raise

def _test_all_answer_options(driver, survey_modal, answer_items, has_other_option):
    """Проверяет все варианты ответов по очереди"""
    print("Проверяем выбор вариантов")
    try:
        for i, answer in enumerate(answer_items):
            checkbox = answer.find_element(By.CSS_SELECTOR, "app-input-checkbox")
            checkbox.click()
            sleep(0.5)
            
            # Проверяем что вариант отмечен
            check_mark = checkbox.find_element(By.CSS_SELECTOR, ".check-mark-container div")
            is_checked = "check-mark-checked" in check_mark.get_attribute("class")
            assert is_checked, f"Вариант {i+1} не отмечен как выбранный"
            print(f" - Вариант {i+1} успешно выбран")
            
            # Получаем кнопку
            next_button = _get_next_button(driver, survey_modal)
            
            # Если это вариант "Другое"
            if has_other_option and i == len(answer_items) - 1:
                # Для "Другого" кнопка должна оставаться неактивной
                assert "state-disabled" in next_button.get_attribute("class"), \
                    "Кнопка должна быть неактивной для варианта 'Другое' без текста"
                print("   - Кнопка осталась неактивной для 'Другого' (корректно)")
                
                # Тестируем текстовое поле
                _test_other_option(driver, survey_modal)
            else:
                # Для обычных вариантов кнопка должна стать активной
                assert "state-default" in next_button.get_attribute("class"), \
                    "Кнопка должна стать активной после выбора обычного варианта"
                print("   - Кнопка стала активной после выбора (корректно)")
            
            # Снимаем выбор для следующего теста
            checkbox.click()
            sleep(0.5)
    except Exception as e:
        print(f"Ошибка при проверке вариантов ответа: {str(e)}")
        raise

def _wait_for_modal_close(driver, current_heading):
    """Ожидает закрытия текущей модалки"""
    try:
        # Ждем исчезновения текущего заголовка
        WebDriverWait(driver, 10).until(
            lambda d: current_heading not in d.page_source)
        
        # Дополнительная проверка что модалка действительно исчезла
        WebDriverWait(driver, 3).until(
            EC.invisibility_of_element_located((By.TAG_NAME, COMMON_MODAL_TAG)))
        
        return True
    except Exception as e:
        print(f" - Предупреждение: не удалось подтвердить закрытие модалки стандартным способом: {str(e)}")
        
        # Альтернативная проверка - ищем элементы предыдущей модалки
        try:
            elements = driver.find_elements(By.CSS_SELECTOR, f"{COMMON_MODAL_TAG} .heading-18 span")
            if elements:
                assert elements[0].text != current_heading, "Заголовок предыдущей модалки все еще отображается"
            print(" - Подтверждено закрытие модалки альтернативным способом")
            return True
        except Exception as alt_e:
            print(f" - Не удалось подтвердить закрытие модалки альтернативным способом: {str(alt_e)}")
            return False

def _complete_survey_randomly(driver, survey_modal, answer_items, has_other_option, current_heading):
    """Завершает опрос, выбирая случайный вариант"""
    print("Выбираем случайный вариант для завершения")
    try:
        selected_option = random.choice(answer_items)
        selected_option.find_element(By.CSS_SELECTOR, "app-input-checkbox").click()
        sleep(1)
        
        # Если выбран вариант "Другое"
        if has_other_option and selected_option == answer_items[-1]:
            text_area = _wait_for_visible(driver, (By.CSS_SELECTOR, "app-input textarea"))
            random_text = "".join(random.choices(string.ascii_letters, k=MIN_OTHER_TEXT_LENGTH))
            text_area.send_keys(random_text)
            print(f" - Ввели текст для варианта 'Другое': {random_text}")
            sleep(1)
        
        print("Нажимаем кнопку 'Далее'")
        next_button = _get_next_button(driver, survey_modal)
        assert "state-default" in next_button.get_attribute("class"), "Кнопка должна быть активной перед нажатием"
        next_button.click()
        print(f" - Кнопка '{NEXT_BUTTON_TEXT}' нажата")
        
        print("Ожидаем закрытия модалки")
        if not _wait_for_modal_close(driver, current_heading):
            raise Exception("Не удалось подтвердить закрытие модалки опросника")
        print(" - Опросник закрыт")

    except Exception as e:
        print(f"Ошибка при завершении опроса: {str(e)}")
        raise

def process_survey(driver, questionnaire_params):
    """
    Обрабатывает опросник на основе переданных параметров
    
    Параметры:
    - driver: экземпляр WebDriver
    - questionnaire_params: словарь с параметрами опросника:
        - heading_text: ожидаемый текст заголовка
        - answers: список ожидаемых вариантов ответа
        - has_other_option: bool, есть ли вариант "Другое" (по умолчанию False)
    """
    try:
        # Ждем появления модалки опросника
        print(f"Ожидаем появления модалки опросника")
        survey_modal = _wait_for_visible(driver, (By.TAG_NAME, COMMON_MODAL_TAG))
        print(" - Модалка опросника найдена")

        # Проверяем заголовок
        current_heading = _verify_heading(driver, survey_modal, questionnaire_params['heading_text'])

        # Проверяем варианты ответов
        answer_items = _verify_answers_block(driver, survey_modal, questionnaire_params['answers'])

        # Проверяем начальное состояние кнопки
        _verify_initial_button_state(driver, survey_modal)

        # Проверяем все варианты ответов по очереди
        _test_all_answer_options(driver, survey_modal, answer_items, 
                              questionnaire_params.get('has_other_option', False))

        # Выбираем случайный вариант и завершаем опрос
        _complete_survey_randomly(driver, survey_modal, answer_items, 
                               questionnaire_params.get('has_other_option', False),
                               current_heading)

    except Exception as e:
        print(f"Произошла ошибка в тесте опросника: {str(e)}")
        raise

# Функции для конкретных опросников
def first_survey(driver):
    process_survey(driver, {
        'heading_text': 'Где ты впервые услышал о платформе?',
        'answers': [
            "📺 YouTube-канал «Правого полушария Интроверта»",
            "📱 Соцсети Интроверта",
            "👩‍💻 У блогера",
            "👯 От друзей",
            "🔍 В поисковике",
            "🌐 На другом сайте",
            "Другое"
        ],
        'has_other_option': True
    })

def second_survey(driver):
    process_survey(driver, {
        'heading_text': 'Как долго ты принимал решение о покупке подписки?',
        'answers': [
            "⚡ Купил сразу",
            "⏳ Несколько дней",
            "🗓️ 1–2 недели",
            "📅 Больше месяца",
            "🤷 Даже не помню :)"
        ],
        'has_other_option': False
    })

def third_survey(driver):
    process_survey(driver, {
        'heading_text': 'Зачем тебе подписка?',
        'answers': [
            "🌍 Расширять кругозор",
            "💡 Найти вдохновение и новые идеи",
            "📚 Для работы/учёбы", 
            "📵 Замена соцсетям",
            "🧠 Просто люблю умный контент :)",
            "Другое"
        ],
        'has_other_option': True
    })

def fourth_survey(driver):
    process_survey(driver, {
        'heading_text': 'Что убедило тебя наконец-то оформить подписку?',
        'answers': [
            "👩‍💻 Рекомендация блогера, которому доверяю",
            "📺 Реклама на YouTube",
            "📱 Пост/реклама в соцсетях", 
            "🎯 Заинтересовала конкретная лекция",
            "💸 Акция или скидка",
            "🗣️ Разговор с другом",
            "Другое"
        ],
        'has_other_option': True
    })
 
def fifth_survey(driver):
    process_survey(driver, {
        'heading_text': 'Что сильнее всего повлияло на решение подписаться?',
        'answers': [
            "🎓 Интересные темы лекций",
            "🗣 Преподаватели и лекторы",
            "🧩 Удобный формат лекций", 
            "🔓 Безлимитный доступ к контенту",
            "⭐ Отзывы и рекомендации",
            "💸 Акция/скидка/пробный период",
            "Другое"
        ],
        'has_other_option': True
    })
  
def sixth_survey(driver):
    process_survey(driver, {
        'heading_text': 'Что убедит тебя продлить подписку в будущем?',
        'answers': [
            "🆕 Новые лекции, которые мне интересны",
            "🧘 Лектор меняет мой взгляд на мир",
            "📈 Ощущение развития", 
            "🎮 Игровые механики и доп. материалы",
            "📲 Удобство платформы",
            "Другое"
        ],
        'has_other_option': True
    })
