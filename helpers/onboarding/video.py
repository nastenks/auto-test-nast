from time import sleep
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def check_video_block(driver):
    """
    Проверяет блок с видео и взаимодействует с ним
    Возвращает True, если все проверки пройдены успешно
    """
    try:
        print("=== Начинаем проверку видео-блока ===")
        
        # 1. Находим основной блок с видео
        video_block = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.CLASS_NAME, "video-format"))
        )
        print("Блок video-format найден")
        # Прокручиваем к видео, чтобы инициировать загрузку плеера
        try:
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", video_block)
        except Exception:
            pass
        
        # 2. Проверяем внутренние блоки
        right_margin_block = video_block.find_element(By.CLASS_NAME, "video-format-right-margin")
        padding_block = video_block.find_element(By.CLASS_NAME, "video-format-padding")
        print("Внутренние блоки найдены")
        
        # 3. Проверяем кнопку (должна быть неактивна)
        button = padding_block.find_element(By.CSS_SELECTOR, "button.afi-button")
        assert "state-disabled" in button.get_attribute("class"), "Кнопка должна быть неактивной до просмотра видео"
        print("Кнопка неактивна (корректно)")
        
        # 4. Проверяем iframe: ждём появления и видимости
        iframe = WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, "iframe#kinescopeVideo"))
        )

        # Проверяем основные атрибуты iframe (допускаем вариативность порядка/значений)
        allow_attr = iframe.get_attribute("allow") or ""
        required_allow = [
            "fullscreen",
            "picture-in-picture",
            "encrypted-media",
            "autoplay",
            "gyroscope",
            "accelerometer",
            "clipboard-write",
            "screen-wake-lock",
        ]
        assert all(item in allow_attr for item in required_allow), "Некорректные разрешения iframe"

        # allowfullscreen может возвращаться как пустая строка, "true" или просто присутствовать
        has_allowfullscreen = iframe.get_attribute("allowfullscreen") is not None
        assert has_allowfullscreen, "Атрибут allowfullscreen должен быть установлен"
        assert "kinescope.io" in iframe.get_attribute("src"), "Некорректный src у iframe"
        print("Параметры iframe проверены")
        
        # 5. Проверяем видео-плеер
        video_player = video_block.find_element(By.CSS_SELECTOR, "div.kin-pl-wt29st video")
        
        # Проверяем атрибуты видео
        assert video_player.get_attribute("playsinline") == "", "Должен быть playsinline"
        assert video_player.get_attribute("controlslist") == "nodownload", "Должен быть controlslist=nodownload"
        assert video_player.get_attribute("preload") == "metadata", "Должен быть preload=metadata"
        print("Параметры видео проверены")
        
        # 6. Проверяем элементы управления
        controls = video_block.find_element(By.CSS_SELECTOR, "div.kin-pl-1w9gvel")
        
        # Проверка скорости (должна быть 1x)
        speed_control = controls.find_element(By.CSS_SELECTOR, "div[aria-label='Скорость']")
        assert speed_control.text == "1x", "Скорость должна быть 1x по умолчанию"
        
        # Проверка субтитров (должны быть доступны)
        subtitles_button = controls.find_element(By.CSS_SELECTOR, "button[aria-label='Субтитры']")
        assert subtitles_button.is_displayed(), "Кнопка субтитров должна быть видима"
        
        # Проверка звука (должен быть выключен)
        mute_button = controls.find_element(By.CSS_SELECTOR, "button[aria-label*='Включить звук']")
        assert "muted" in video_player.get_attribute("class") or video_player.get_attribute("muted") == "true", "Звук должен быть выключен"
        print("Элементы управления проверены")
        
        # 7. Ждем 50 секунд (имитация просмотра видео)
        print("Ожидаем 50 секунд...")
        sleep(50)
        
        # 8. Проверяем, что кнопка стала активной
        button = padding_block.find_element(By.CSS_SELECTOR, "button.afi-button")
        assert "state-default" in button.get_attribute("class"), "Кнопка должна стать активной после просмотра"
        print("Кнопка активна (корректно)")
        
        # 9. Нажимаем кнопку "Продолжить"
        button.click()
        print("Нажата кнопка 'Продолжить'")
        sleep(1)
        
        # 10. Проверяем, что iframe исчез
        WebDriverWait(driver, 10).until(
            EC.invisibility_of_element_located((By.CSS_SELECTOR, "iframe#kinescopeVideo"))
        )
        print("Iframe скрыт - видео завершено")
        
        return True
        
    except Exception as e:
        # Не подавляем исключение: пробрасываем дальше, чтобы в отчёте был полный стек из этой функции
        print(f"Ошибка при проверке видео-блока: {str(e)}")
        raise