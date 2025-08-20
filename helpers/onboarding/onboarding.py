from time import sleep
from .oprosnik import first_survey, second_survey, third_survey, fourth_survey, fifth_survey, sixth_survey
from .video import check_video_block

def run_pre_onboarding(driver):
    """Запуск всех проверок пре-онбординга"""
    print("\n=== Начало пре-онбординга ===")
    
    # Запускаем тест опросника
    first_survey(driver)
    second_survey(driver)
    third_survey(driver)
    fourth_survey(driver)
    fifth_survey(driver)
    sixth_survey(driver)
    sleep(15)

    assert check_video_block(driver), "Проверка видео-блока не пройдена"

    print("=== Пре-онбординг успешно завершен ===")
    return True