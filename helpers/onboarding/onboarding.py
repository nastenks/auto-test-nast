from time import sleep
from typing import Optional
from .oprosnik import (
    first_survey,
    second_survey,
    third_survey,
    fourth_survey,
    fifth_survey,
    sixth_survey,
)
from .video import check_video_block
from .oprosnik_skip import skip_oprosnik
from .oprosnik_skip_random import skip_oprosnik_random
from .video_skip import skip_pre_onboarding_video
from .testik import run_pre_onboarding_sections, run_final_slide
from .tinder_random import handle_tinder_onboarding
from .qr_skip import skip_qr_modal

# def run_pre_onboarding(driver):
#     """Запуск всех проверок пре-онбординга"""
#     print("\n=== Начало пре-онбординга ===")
    
#     # Запускаем тест опросника
#     first_survey(driver)
#     second_survey(driver)
#     third_survey(driver)
#     fourth_survey(driver)
#     fifth_survey(driver)
#     sixth_survey(driver)
#     sleep(15)

#     assert check_video_block(driver), "Проверка видео-блока не пройдена"

#     print("=== Пре-онбординг успешно завершен ===")
#     return True


def run_onboarding_flow(driver, oprosnik_steps: Optional[int] = None):
    """
    Текущий онбординг-флоу, используемый в тесте подписки:
      1) Закрыть модалку опросника
      2) Пропустить видео
      3) Пройти pre-onboarding секции
      4) Обработать финальный слайд
      5) Обработать модалку тиндера
      6) Обработать модалку подтверждения отмены тиндера
      7) Пропустить модалку QR-кода
    """
    print("\n=== Старт текущего онбординг-флоу ===")

    # Закрываем модалку опросника
    # По умолчанию — рандомный шаг закрытия (0..6).
    # Чтобы сделать детерминированно, укажите steps (например, 3):
    # oprosnik_result = skip_oprosnik_random(driver, steps=3)
    oprosnik_result = skip_oprosnik_random(driver, steps=oprosnik_steps)
    # Статус опросника: либо «закрыт на N‑м вопросе», либо «пройден полностью»
    if oprosnik_result.get("mode") == "completed_all":
        oprosnik_status = "опросник пройден полностью"
    else:
        passed = oprosnik_result.get("passed", 0) or 0
        # Требуются статусы только 1..6, поэтому 0 трактуем как 1
        closed_on = min(max(passed, 1), 6)
        oprosnik_status = f"опросник закрыт на {closed_on}-м вопросе"

    # Пропускаем модалку видео
    skip_pre_onboarding_video(driver)
    video_status = "skipped"

    # Проходим pre-onboarding секции
    quiz_info = run_pre_onboarding_sections(driver) or {"quiz_choices": []}

    # Финальный слайд (7)
    run_final_slide(driver)

    # Тиндер-онбординг: может быть скипнут сразу, частично пройден или пройден полностью
    tinder_info = handle_tinder_onboarding(driver)
    if tinder_info.get("completed_fully"):
        tinder_status = "completed_fully"
        tinder_cancel_status = "not_needed"
    elif tinder_info.get("skipped_immediately"):
        tinder_status = "skipped_immediately"
        tinder_cancel_status = "handled"
    else:
        tinder_status = "partial"
        tinder_cancel_status = "handled"

    # Модалка QR-кода
    skip_qr_modal(driver)
    qr_status = "skipped"

    print("=== Онбординг-флоу завершен ===")
    return {
        "oprosnik": oprosnik_status,
        "video": video_status,
        "quiz_choices": quiz_info.get("quiz_choices", []),
        "tinder": tinder_status,
        "tinder_cancel": tinder_cancel_status,
        "selected_themes": tinder_info.get("selected_themes", []),
        "theme_goals": tinder_info.get("theme_goals", {}),
        "liked_lectures": tinder_info.get("liked_lectures", []),
        "qr": qr_status,
    }