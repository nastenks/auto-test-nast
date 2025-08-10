from time import sleep
from .oprosnik import first_questionnaire

def run_pre_onboarding(driver):
    """Запуск всех проверок пре-онбординга"""
    print("\n=== Начало пре-онбординга ===")
    
    # Запускаем тест опросника
    first_questionnaire(driver)
    sleep(1)
    
    # Здесь будут другие модалки онбординга
    # ...
    
    print("=== Пре-онбординг успешно завершен ===")
    return True