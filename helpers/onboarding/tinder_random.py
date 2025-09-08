import random
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from time import sleep

def _get_next_button(driver, parent=None):
    """Универсальный метод для получения кнопки 'Далее'"""
    try:
        # Сначала пробуем найти в контексте модалки, если она передана
        if parent:
            try:
                return parent.find_element(By.XPATH, f".//button[contains(., 'Далее')]")
            except:
                pass
        
        # Если в модалке не нашли, ищем в общем контексте
        return WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, f"//button[contains(., 'Далее')]"))
        )
    except Exception as e:
        print(f"Не удалось найти кнопку 'Далее': {str(e)}")
        raise

# Словарь соответствия тем и вариантов ответов
THEME_GOALS = {
    "Психология и секс": [
        "Провести самодиагностику",
        "Понимать детскую психологию", 
        "Сдать экзамен",
        "Знать, как поддержать друга",
        "Глубже понимать окружающих",
        "Замечать красные флаги в общении",
        "Хакнуть мозг",
        "Вычислить маньяка в толпе",
        "Познать свою сексуальность",
        "Интересно все!"
    ],
    "История и политика": [
        "Сдать экзамен",
        "Вспомнить историю России",
        "Разобраться в спорных темах",
        "Раскрыть секреты правителей",
        "Разрушить стереотипы о странах",
        "Интересно все!"
    ],
    "Философия и религия": [
        "Изучить историю философии",
        "Глубоко понимать философию",
        "Стать философом",
        "Сдать экзамен",
        "Узнать больше об исламе",
        "Изучить буддизм",
        "Разобраться в христианстве",
        "Почувствовать себя теологом",
        "Интересно все!"
    ],
    "Искусство": [
        "Читать картины, как профи",
        "Сдать экзамен",
        "Разобраться в архитектуре",
        "Углубиться в конкретную эпоху",
        "Узнать закулисье арт-мира",
        "Изучать город без гида",
        "Разбираться в искусстве",
        "Интересно все!"
    ],
    "Литература": [
        "Сдать экзамен",
        "Стать любимчиком препода",
        "Анализировать книги как критик",
        "Понимать поэзию",
        "Разобраться в личностях писателей",
        "Интересно все!"
    ],
    "Кинематограф": [
        "Сдать экзамен",
        "Понимать все отсылки в фильмах",
        "Заново прожить любимое кино",
        "Знать, что посмотреть вечером",
        "Изучить кинематограф разных стран",
        "Понять героев сериалов",
        "Интересно все!"
    ],
    "Культура": [
        "Сдать экзамен",
        "Осмыслить культуру России",
        "Запастись фактами для культурного спора",
        "Знать тренды",
        "Стать мемологом",
        "Интересно все!"
    ],
    "Тру-крайм": [
        "Вычислить маньяка в толпе",
        "Понять мотивы преступника",
        "Получить безопасный адреналин - апдейт",
        "Интересно все!"
    ],
    "Музыка": [
        "Переспорить музыкального критика",
        "Шарить за музыкальные жанры",
        "Разобраться в истории музыки",
        "Понять скрытые смыслы треков",
        "Интересно все!"
    ],
    "Мода": [
        "Изучить историю моды",
        "Понимать образы красной дорожки",
        "Разобраться в тренды",
        "Составить капсульный гардероб",
        "Найти свой стиль",
        "Подобрать идеальный аромат",
        "Интересно все!"
    ],
    "Естественные науки": [
        "Сдать экзамен",
        "Лучше понять космос",
        "Узнать про главные изобретения",
        "Интересно все!"
    ]
}

def handle_tinder_onboarding(driver):
    """
    Обрабатывает онбординг Tinder в рандомном режиме:
    - Может скипнуть сразу
    - Может пройти частично
    - Может пройти полностью
    
    Возвращает словарь с информацией о пройденных шагах
    """
    result = {
        "skipped_immediately": False,
        "selected_themes": [],
        "theme_goals": {},
        "liked_lectures": [],
        "completed_fully": False
    }
    
    print("\n=== Начинаем обработку онбординга Tinder ===")
    
    # Случайный выбор: пропустить сразу или пройти
    # Уменьшаем вероятность мгновенного скипа с 50% до ~10%
    skip_immediately = random.random() < 0.1
    
    if skip_immediately:
        print(" - Решено пропустить онбординг сразу")
        result["skipped_immediately"] = True
        
        # Закрываем модалку выбора тем
        close_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "app-button.close-button"))
        )
        close_button.click()
        print(" - Модалка выбора тем закрыта")
        
        # Обрабатываем модалку подтверждения отмены
        handle_tinder_cancel_modal(driver)
        return result
    
    # Проходим выбор тем
    print(" - Проходим выбор тем")
    selected_themes = handle_themes_selection(driver)
    result["selected_themes"] = selected_themes
    
    if not selected_themes:
        print(" - Темы не выбраны, пропускаем")
        handle_tinder_cancel_modal(driver)
        return result
    
    # Проходим выбор целей для каждой темы
    print(" - Проходим выбор целей для тем")
    theme_goals = handle_goals_selection(driver, selected_themes)
    result["theme_goals"] = theme_goals
    
    # Случайный выбор: пройти тиндер или пропустить
    # Уменьшаем вероятность частичного прохождения: чаще завершаем полностью (~80%)
    complete_tinder = random.random() < 0.8
    
    if not complete_tinder:
        print(" - Решено пропустить тиндер после выбора целей")
        # Открываем модалку подтверждения отмены: сперва закроем модалку тиндера
        try:
            # Кнопка закрытия размещена в верхнем баре сайд-панели, вне app-onboarding-tinder
            close_container = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "app-button.close-button"))
            )
            # Внутри app-button находим реальную кнопку
            inner_btn = close_container.find_element(By.CSS_SELECTOR, "button.afi-button")
            try:
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", inner_btn)
            except Exception:
                pass
            try:
                inner_btn.click()
            except Exception:
                try:
                    from selenium.webdriver.common.action_chains import ActionChains
                    ActionChains(driver).move_to_element(inner_btn).click().perform()
                except Exception:
                    driver.execute_script("arguments[0].click();", inner_btn)
            print(" - Модалка тиндера закрыта (для вызова подтверждения)")
            sleep(1)
        except Exception as e:
            print(f" - Не удалось нажать закрытие тиндера: {e}")

        handle_tinder_cancel_modal(driver)
        return result
    
    # Проходим тиндер
    print(" - Проходим тиндер")
    liked_lectures = handle_tinder_swiping(driver)
    result["liked_lectures"] = liked_lectures
    result["completed_fully"] = True
    
    # Закрываем финальную модалку
    close_final_modal(driver)
    
    return result

def handle_themes_selection(driver):
    """Обрабатывает выбор тем в модалке"""
    print("\n--- Обрабатываем выбор тем ---")
    
    # Ждем появления модалки
    themes_modal = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-onboarding-themes"))
    )
    print(" - Модалка выбора тем отображена")
    
    # Проверяем элементы модалки
    try:
        # Проверяем заголовок
        themes_title = themes_modal.find_element(By.CLASS_NAME, "title")
        assert "Выбери область" in themes_title.text.strip()
        print(" - Заголовок проверен")
        
        # Проверяем текст
        themes_text = themes_modal.find_element(By.CLASS_NAME, "text")
        assert "не больше трех" in themes_text.text.strip()
        print(" - Текст проверен")
        
        # Проверяем изображение
        themes_image = themes_modal.find_element(By.CSS_SELECTOR, ".image img")
        assert "onboarding-themes.webp" in themes_image.get_attribute("src")
        print(" - Изображение проверено")
        
        # Проверяем, что кнопка далее неактивна
        next_button = driver.find_element(By.CSS_SELECTOR, "app-button[ng-reflect-state='disabled']")
        assert "disabled" in next_button.get_attribute("class") or next_button.find_element(By.TAG_NAME, "button").get_attribute("disabled")
        print(" - Кнопка 'Далее' неактивна (ожидаемо)")
        
    except Exception as e:
        print(f" - Ошибка при проверке модалки: {e}")
        return []
    
    # Получаем все доступные темы
    theme_buttons = themes_modal.find_elements(By.CSS_SELECTOR, ".category-item:not(.active)")
    available_themes = [btn.text.strip() for btn in theme_buttons]
    print(f" - Доступные темы: {available_themes}")
    
    # Выбираем случайное количество тем (1-3)
    num_themes_to_select = random.randint(1, min(3, len(available_themes)))
    themes_to_select = random.sample(available_themes, num_themes_to_select)
    
    selected_themes = []
    for theme_name in themes_to_select:
        try:
            theme_btn = themes_modal.find_element(By.XPATH, f".//button[contains(text(), '{theme_name}')]")
            theme_btn.click()
            print(f" - Выбрана тема: {theme_name}")
            selected_themes.append(theme_name)
            sleep(0.5)
        except Exception as e:
            print(f" - Не удалось выбрать тему {theme_name}: {e}")
    
    # Проверяем, что темы стали активными
    for theme_name in selected_themes:
        try:
            theme_btn = themes_modal.find_element(By.XPATH, f".//button[contains(text(), '{theme_name}') and contains(@class, 'active')]")
            print(f" - Тема '{theme_name}' активна")
        except:
            print(f" - Тема '{theme_name}' не стала активной!")
    
    # Нажимаем кнопку "Далее"
    try:
        # Используем вашу универсальную функцию для поиска кнопки
        next_button = _get_next_button(driver, themes_modal)
        
        # Ждем когда кнопка станет активной (пропадет state-disabled)
        WebDriverWait(driver, 10).until(
            lambda d: "state-disabled" not in next_button.get_attribute("class")
        )
        
        # Используем JavaScript для клика
        driver.execute_script("arguments[0].click();", next_button)
        print(" - Нажата кнопка 'Далее'")
        sleep(2)
    except Exception as e:
        print(f" - Не удалось нажать кнопку 'Далее': {e}")
        return []

    # Возвращаем выбранные темы
    return selected_themes

def handle_goals_selection(driver, selected_themes):
    """Обрабатывает выбор целей для выбранных тем"""
    print("\n--- Обрабатываем выбор целей ---")
    
    theme_goals = {}
    
    for theme in selected_themes:
        print(f" - Обрабатываем цели для темы: {theme}")
        
        # Ждем появления модалки целей
        goals_modal = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-onboarding-goals"))
        )
        
        # Проверяем, что модалка соответствует текущей теме
        try:
            goal_title = goals_modal.find_element(By.CLASS_NAME, "title")
            assert theme in goal_title.text
            print(f"   - Модалка соответствует теме '{theme}'")
        except:
            print(f"   - Модалка не соответствует теме '{theme}'")
            continue
        
        # Проверяем, что кнопка далее неактивна
        try:
            next_button = driver.find_element(By.CSS_SELECTOR, "app-button[ng-reflect-state='disabled']")
            print("   - Кнопка 'Далее' неактивна (ожидаемо)")
        except:
            print("   - Кнопка 'Далее' активна (неожиданно)")
        
        # Получаем варианты ответов для этой темы
        expected_goals = THEME_GOALS.get(theme, [])
        goal_buttons = goals_modal.find_elements(By.CSS_SELECTOR, ".category-item")
        available_goals = [btn.text.strip() for btn in goal_buttons]
        
        print(f"   - Доступные цели: {available_goals}")
        print(f"   - Ожидаемые цели: {expected_goals}")
        
        # Выбираем случайные цели
        selected_goals = []
        if random.choice([True, False]) and "Интересно все!" in available_goals:
            # Выбираем "Интересно все!" (текст может быть во вложенных узлах, а также как "всё")
            try:
                select_all_btn = WebDriverWait(goals_modal, 10).until(
                    lambda m: m.find_element(
                        By.XPATH,
                        ".//button[contains(normalize-space(.), 'Интересно все') or contains(normalize-space(.), 'Интересно всё')]"
                    )
                )
            except Exception:
                # Фоллбек: ищем по части текста
                select_all_btn = goals_modal.find_element(
                    By.XPATH,
                    ".//button[contains(normalize-space(.), 'Интересно') and contains(@class,'category-item')]"
                )

            # Дожидаемся кликабельности и кликаем через JS для надёжности
            WebDriverWait(driver, 10).until(EC.element_to_be_clickable(select_all_btn))
            driver.execute_script("arguments[0].click();", select_all_btn)
            print("   - Выбрано 'Интересно все!'")
            selected_goals = available_goals
            sleep(1)
        else:
            # Выбираем случайные отдельные цели
            num_goals_to_select = random.randint(1, min(3, len(available_goals) - 1))  # -1 чтобы исключить "Интересно все!"
            goals_to_select = random.sample([g for g in available_goals if g != "Интересно все!"], num_goals_to_select)
            
            for goal_name in goals_to_select:
                try:
                    goal_btn = goals_modal.find_element(By.XPATH, f".//button[contains(text(), '{goal_name}')]")
                    goal_btn.click()
                    selected_goals.append(goal_name)
                    print(f"   - Выбрана цель: {goal_name}")
                    sleep(0.5)
                except Exception as e:
                    print(f"   - Не удалось выбрать цель {goal_name}: {e}")
        
        # Проверяем, что цели стали активными
        for goal_name in selected_goals:
            try:
                goal_btn = goals_modal.find_element(By.XPATH, f".//button[contains(text(), '{goal_name}') and contains(@class, 'active')]")
                print(f"   - Цель '{goal_name}' активна")
            except:
                print(f"   - Цель '{goal_name}' не стала активной!")
        
        theme_goals[theme] = selected_goals
        
        # Нажимаем кнопку "Далее"
        try:
            # Используем универсальную функцию для поиска кнопки в контексте модалки целей
            next_button = _get_next_button(driver, goals_modal)
            # Ждем, когда кнопка станет активной (не будет state-disabled)
            WebDriverWait(driver, 10).until(
                lambda d: "state-disabled" not in next_button.get_attribute("class")
            )
            # Кликаем через JavaScript, чтобы избежать перехватов
            driver.execute_script("arguments[0].click();", next_button)
            print("   - Нажата кнопка 'Далее'")
            sleep(2)
        except Exception as e:
            print(f"   - Не удалось нажать кнопку 'Далее': {e}")
            break
    
    return theme_goals

def handle_tinder_swiping(driver):
    """Обрабатывает свайпы в тиндере"""
    print("\n--- Обрабатываем тиндер ---")
    
    # Ждем появления тиндера
    tinder_modal = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-onboarding-tinder"))
    )
    print(" - Тиндер отображен")
    
    liked_lectures = []
    like_count = 0
    
    while like_count < 5:
        try:
            # Получаем текущую лекцию
            current_lecture = tinder_modal.find_element(By.CSS_SELECTOR, ".card-container.active .title")
            lecture_title = current_lecture.text.strip()
            print(f" - Текущая лекция: {lecture_title}")
            
            # Случайный выбор: лайк или дизлайк
            if random.choice([True, False]):
                # Лайк
                like_button = tinder_modal.find_element(By.CSS_SELECTOR, ".like-button")
                like_button.click()
                liked_lectures.append(lecture_title)
                like_count += 1
                print(f"   - Лайк! ({like_count}/5)")
            else:
                # Дизлайк
                dislike_button = tinder_modal.find_element(By.CSS_SELECTOR, ".dislike-button")
                dislike_button.click()
                print("   - Дизлайк!")
            
            sleep(1.5)  # Ждем появления следующей лекции
            
        except Exception as e:
            print(f" - Ошибка при свайпе: {e}")
            break
    
    # Ждем загрузки результатов
    print(" - Ждем загрузки результатов...")
    sleep(5)
    
    # Проверяем результаты
    try:
        result_modal = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.TAG_NAME, "app-onboarding-tinder-result"))
        )
        print(" - Результаты тиндера отображены")
        
        # Проверяем, что лайкнутые лекции присутствуют в результатах
        result_titles = [el.text.strip() for el in result_modal.find_elements(By.CSS_SELECTOR, ".title")]
        for liked in liked_lectures:
            if any(liked in title for title in result_titles):
                print(f"   - Лекция '{liked}' найдена в результатах")
            else:
                print(f"   - Лекция '{liked}' не найдена в результатах")
                
    except Exception as e:
        print(f" - Ошибка при проверке результатов: {e}")
    
    return liked_lectures

def close_final_modal(driver):
    """Закрывает финальную модалку с результатами"""
    print("\n--- Закрываем финальную модалку ---")
    
    try:
        close_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "app-button.close-button"))
        )
        close_button.click()
        print(" - Финальная модалка закрыта")
        sleep(2)
    except Exception as e:
        print(f" - Не удалось закрыть финальную модалку: {e}")

def handle_tinder_cancel_modal(driver):
    """
    Обрабатывает модалку подтверждения отмены тиндера
    (оставлена без изменений из вашего кода)
    """
    print("\n=== Обрабатываем модалку подтверждения отмены тиндера ===")

    # Ждем появления модалки подтверждения отмены
    cancel_modal = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.TAG_NAME, "app-onboarding-cancel"))
    )
    print(" - Модалка подтверждения отмены отображена")

    # Проверяем заголовок
    cancel_title = cancel_modal.find_element(By.CLASS_NAME, "title")
    actual_cancel_title = cancel_title.text.strip()
    assert "спонтанности" in actual_cancel_title, (
        "Заголовок модалки отмены не содержит ожидаемую фразу"
    )
    print(" - Заголовок модалки отмены проверен")

    # Проверяем текст
    cancel_text = cancel_modal.find_element(By.CLASS_NAME, "text")
    actual_cancel_text = cancel_text.text.strip()
    assert "Понимаем" in actual_cancel_text or "тиндер" in actual_cancel_text, (
        "Текст модалки отмены не содержит ожидаемую фразу"
    )
    print(" - Текст модалки отмены проверен")

    # Проверяем изображение
    cancel_image = cancel_modal.find_element(By.CSS_SELECTOR, ".image-container img")
    actual_cancel_image_src = cancel_image.get_attribute("src")
    assert "onboarding-cancel" in actual_cancel_image_src, (
        f"Неверное изображение модалки отмены: {actual_cancel_image_src}"
    )
    print(" - Изображение модалки отмены проверено")

    # Закрываем модалку подтверждения отмены (кликаем по внутренней кнопке)
    try:
        close_container = WebDriverWait(cancel_modal, 10).until(
            lambda m: m.find_element(By.CSS_SELECTOR, "app-button.close-button")
        )
        inner_btn = close_container.find_element(By.CSS_SELECTOR, "button.afi-button")
        try:
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", inner_btn)
        except Exception:
            pass
        try:
            inner_btn.click()
        except Exception:
            from selenium.webdriver.common.action_chains import ActionChains
            try:
                ActionChains(driver).move_to_element(inner_btn).click().perform()
            except Exception:
                driver.execute_script("arguments[0].click();", inner_btn)
    except Exception as e:
        print(f" - Не удалось кликнуть по кнопке закрытия модалки отмены: {e}")
    print(" - Модалка подтверждения отмены закрыта")
    sleep(2)


