from selenium.webdriver.common.by import By


def check_subscription_status_in_profile(subscription_info) -> bool:
    """
    Проверяет статус подписки в блоке профиля `subscription_info`.
    Возвращает True, если все проверки прошли успешно, иначе False.
    """
    try:
        # Проверяем статус "Активная"
        status_element = subscription_info.find_element(
            By.XPATH,
            ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/STATUS/ACTIVE']",
        )
        status_text = status_element.text.strip()
        assert (
            status_text == "Активная"
        ), f"Статус подписки: ожидалось 'Активная', получено '{status_text}'"
        print(" - Статус подписки: Активная ✓")

        # Проверяем период подписки (например, "на 365 дней")
        period_element = subscription_info.find_element(
            By.XPATH,
            ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/PERIOD/SUBSCRIPTION']",
        )
        period_text = period_element.text.strip()
        assert (
            "дней" in period_text or "день" in period_text
        ), f"Период подписки не содержит ожидаемый текст: '{period_text}'"
        print(f" - Период подписки: {period_text} ✓")

        # Проверяем цену (формат "XXX ₽/мес")
        price_element = subscription_info.find_element(
            By.XPATH, ".//span[contains(text(), '₽/мес')]"
        )
        price_text = price_element.text.strip()
        assert "₽/мес" in price_text, f"Цена подписки не в ожидаемом формате: '{price_text}'"
        print(f" - Цена подписки: {price_text} ✓")

        # Проверяем дату окончания (формат "до DD.MM.YYYY")
        end_date_element = subscription_info.find_element(
            By.XPATH,
            ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/END_DATE']",
        )
        end_date_text = end_date_element.text.strip()
        assert end_date_text.startswith("до ") and len(end_date_text) > 5, (
            f"Дата окончания в неверном формате: '{end_date_text}'"
        )
        print(f" - Дата окончания: {end_date_text} ✓")

        return True

    except Exception as e:
        print(f"Ошибка при проверке статуса подписки: {e}")
        return False
