from time import sleep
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
from .video_skip import skip_pre_onboarding_video
from .testik import run_pre_onboarding_sections, run_final_slide
from .tinder_skip import skip_tinder_modal, handle_tinder_cancel_modal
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


def run_onboarding_flow(driver):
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
    skip_oprosnik(driver)
    oprosnik_status = "skipped"

    # Пропускаем модалку видео
    skip_pre_onboarding_video(driver)
    video_status = "skipped"

    # Проходим pre-onboarding секции
    quiz_info = run_pre_onboarding_sections(driver) or {"quiz_choices": []}

    # Финальный слайд (7)
    run_final_slide(driver)

    # Модалка тиндера
    skip_tinder_modal(driver)

    # Модалка подтверждения отмены тиндера
    handle_tinder_cancel_modal(driver)
    tinder_cancel_status = "handled"

    # Модалка QR-кода
    skip_qr_modal(driver)
    qr_status = "skipped"

    print("=== Онбординг-флоу завершен ===")
    return {
        "oprosnik": oprosnik_status,
        "video": video_status,
        "quiz_choices": quiz_info.get("quiz_choices", []),
        "tinder_cancel": tinder_cancel_status,
        "qr": qr_status,
    }