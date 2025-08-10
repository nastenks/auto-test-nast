from time import sleep
import random
import string
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def first_questionnaire(driver):
    try:
        # 1) Ждем появления модалки опросника
        print("Шаг 1: Ожидаем появления модалки опросника")
        survey_modal = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-pre-onboarding-source-survey"))
        )
        print(" - Модалка опросника найдена")

        # 2) Проверяем заголовок
        print("Шаг 2: Проверяем заголовок опросника")
        heading = survey_modal.find_element(By.CSS_SELECTOR, ".heading-18 span")
        assert heading.text == "Где ты впервые услышал о платформе?", "Неверный текст заголовка"
        print(" - Заголовок верный: 'Где ты впервые услышал о платформе?'")

        # 3) Проверяем блок с ответами
        print("Шаг 3: Проверяем блок answers")
        answers_block = survey_modal.find_element(By.CLASS_NAME, "answers")
        answer_items = answers_block.find_elements(By.CLASS_NAME, "answer")
        assert len(answer_items) == 7, "Неверное количество вариантов ответа"
        print(" - Блок answers найден, 7 вариантов ответа")

        # 4) Проверяем тексты ответов
        print("Шаг 4: Проверяем тексты ответов")
        expected_answers = [
            "📺 YouTube-канал «Правого полушария Интроверта»",
            "📱 Соцсети Интроверта",
            "👩‍💻 У блогера",
            "👯 От друзей",
            "🔍 В поисковике",
            "🌐 На другом сайте",
            "Другое"
        ]
        
        actual_answers = [item.find_element(By.CSS_SELECTOR, ".regular-14 span").text for item in answer_items]
        for expected, actual in zip(expected_answers, actual_answers):
            assert expected == actual, f"Текст ответа не совпадает: ожидалось '{expected}', получено '{actual}'"
        print(" - Все тексты ответов совпадают с ожидаемыми")

        # 5) Проверяем выбор вариантов
        print("Шаг 5: Проверяем выбор вариантов")
        for i, answer in enumerate(answer_items):
            checkbox = answer.find_element(By.CSS_SELECTOR, "app-input-checkbox")
            checkbox.click()
            sleep(0.5)
            is_checked = "check-mark-checked" in checkbox.find_element(By.CSS_SELECTOR, ".check-mark-container div").get_attribute("class")
            assert is_checked, f"Вариант {i+1} не отмечен как выбранный"
            print(f" - Вариант {i+1} успешно выбран")
            sleep(0.5)
        
        # Шаг 6: Проверяем поведение при выборе "Другое"
        print("Шаг 6: Проверяем поведение при выборе 'Другое'")
        other_option = answer_items[-1]
        other_option.find_element(By.CSS_SELECTOR, "app-input-checkbox").click()
        sleep(1)

        # Явно ждем появления кнопки "Далее" (3 варианта локаторов на выбор)
        try:
            next_button = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.XPATH, "//button[contains(., 'Далее')]"))
                # Или: (By.CSS_SELECTOR, '[data-translate-id*="NEXT_BUTTON"]')
                # Или: (By.CSS_SELECTOR, 'button[class*="state-default"], button[class*="state-disabled"]')
            )
            print(" - Кнопка 'Далее' найдена")
        except Exception as e:
            print(f"Не удалось найти кнопку 'Далее': {str(e)}")
            raise

        # Проверяем что кнопка неактивна
        assert "state-disabled" in next_button.get_attribute("class"), "Кнопка должна быть неактивной"
        print(" - Кнопка 'Далее' неактивна при выборе 'Другое'")

        # Явно ждем появления текстового поля с таймаутом
        try:
            text_area = WebDriverWait(driver, 5).until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, "app-input textarea"))
                # Или: (By.CSS_SELECTOR, 'textarea[placeholder*="ваш вариант"]')
                # Или: (By.XPATH, "//textarea[contains(@ng-reflect-label, 'PRE_ONBOARDING')]")
            )
            print(" - Текстовое поле найдено")
        except Exception as e:
            print(f"Не удалось найти текстовое поле: {str(e)}")
            raise

        # Проверяем что поле доступно для ввода
        assert text_area.is_displayed(), "Поле ввода не отображается"
        assert text_area.is_enabled(), "Поле ввода недоступно для ввода"

        # Вводим 4 символа и проверяем состояние кнопки
        print(" - Вводим 4 символа...")
        text_area.clear()
        text_area.send_keys("1234")
        sleep(1)  # Даем время на обработку ввода

        # Обновляем ссылку на кнопку (на случай если DOM изменился)
        next_button = driver.find_element(By.XPATH, "//button[contains(., 'Далее')]") 
        assert "state-disabled" in next_button.get_attribute("class"), "Кнопка должна оставаться неактивной после 4 символов"
        print(" - Кнопка остается неактивной после ввода 4 символов")

        # Вводим еще 1 символ (итого 5)
        print(" - Вводим еще 1 символ...")
        text_area.send_keys("5")
        sleep(1)  # Даем время на обработку ввода

        # Снова обновляем ссылку на кнопку
        next_button = driver.find_element(By.XPATH, "//button[contains(., 'Далее')]")
        assert "state-default" in next_button.get_attribute("class"), "Кнопка должна стать активной после 5 символов"
        print(" - Кнопка стала активной после ввода 5 символов")
        
        # 7) Выбираем случайный вариант (не "Другое")
        print("Шаг 7: Выбираем случайный вариант (не 'Другое')")
        random.choice(answer_items[:-1]).find_element(By.CSS_SELECTOR, "app-input-checkbox").click()
        sleep(1)
        
        # Проверяем, что текстовое поле скрыто
        text_areas = driver.find_elements(By.CSS_SELECTOR, "app-input textarea")
        assert len(text_areas) == 0 or not text_areas[0].is_displayed(), "Текстовое поле должно быть скрыто"
        print(" - Текстовое поле скрыто при выборе обычного варианта")
        
        # 8) Выбираем случайный вариант (может быть "Другое")
        print("Шаг 8: Выбираем случайный вариант (может быть 'Другое')")
        selected_option = random.choice(answer_items)
        selected_option.find_element(By.CSS_SELECTOR, "app-input-checkbox").click()
        sleep(1)
        
        if selected_option == answer_items[-1]:  # Если выбрано "Другое"
            text_area = survey_modal.find_element(By.CSS_SELECTOR, "app-input textarea")
            text_area.send_keys("".join(random.choices(string.ascii_letters, k=6)))
            sleep(1)
        
        # 9) Нажимаем кнопку "Далее"
        print("Шаг 9: Нажимаем кнопку 'Далее'")
        next_button.click()
        print(" - Кнопка 'Далее' нажата")
        sleep(1)
        
        # 10) Ждем следующую модалку
        print("Шаг 10: Ожидаем следующую модалку")
        WebDriverWait(driver, 10).until(
            EC.invisibility_of_element_located((By.TAG_NAME, "app-pre-onboarding-source-survey"))
        )
        print(" - Опросник закрыт, следующая модалка загружается")
        sleep(1)

    except Exception as e:
        print(f"Произошла ошибка в тесте опросника: {str(e)}")
        raise
    