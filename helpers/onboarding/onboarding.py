from time import sleep
from .oprosnik import first_survey, second_survey, third_survey, fourth_survey, fifth_survey, sixth_survey

def run_pre_onboarding(driver):
    """Запуск всех проверок пре-онбординга"""
    print("\n=== Начало пре-онбординга ===")
    
    # Запускаем тест опросника
    first_survey(driver)
    sleep(1)

    second_survey(driver)
    sleep(1)

    third_survey(driver)
    sleep(1)

    fourth_survey(driver)
    sleep(1)

    fifth_survey(driver)
    sleep(1)

    sixth_survey(driver)
    sleep(1)

    print("=== Пре-онбординг успешно завершен ===")
    return True