from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
import time
from typing import Optional, Tuple


def check_subscription_status_in_profile(subscription_info, token_expected: Optional[str] = None) -> Tuple[bool, str]:
    """
    Проверяет статус подписки в блоке профиля `subscription_info`.
    Если передан `token_expected`, ожидает соответствующий конечный статус:
      - token_expected == "success"    -> ждём статус "Активная"
      - token_expected == "insufficient" -> ждём статус "Истекла"
    Возвращает кортеж (ok: bool, final_status: str).
    """
    try:
        # Защита от StaleElementReference: получаем драйвер и функцию для перевыборки контейнера
        driver = getattr(subscription_info, "_parent", None)
        def get_container():
            try:
                return driver.find_element(By.TAG_NAME, "app-profile-subscription-status-info") if driver else subscription_info
            except Exception:
                return subscription_info

        def read_status() -> str:
            """Возвращает текущий статус по DOM: 'Активная' | 'Истекла' | 'Синхронизируется' | 'unknown'"""
            try:
                container = get_container()
                try:
                    el = container.find_element(By.XPATH,
                        ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/STATUS/ACTIVE']"
                    )
                    txt = el.text.strip()
                    if txt:
                        return txt
                except NoSuchElementException:
                    pass
                try:
                    el = container.find_element(By.XPATH,
                        ".//span[contains(normalize-space(text()), 'Истекла')]"
                    )
                    txt = el.text.strip()
                    if txt:
                        return txt
                except NoSuchElementException:
                    pass
                try:
                    el = container.find_element(By.XPATH,
                        ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/STATUS/IN_PROCESS']"
                    )
                    txt = el.text.strip()
                    if txt:
                        return txt
                except NoSuchElementException:
                    pass
            except StaleElementReferenceException:
                return 'unknown'
            return 'unknown'

        # Ждём, если статус ещё "Синхронизируется"
        in_process_xpath = ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/STATUS/IN_PROCESS']"
        timeout_seconds = 60
        poll_interval = 0.5
        deadline = time.time() + timeout_seconds

        while time.time() < deadline:
            try:
                container = get_container()
                in_process_el = container.find_element(By.XPATH, in_process_xpath)
                status_text = in_process_el.text.strip()
                if status_text == "Синхронизируется":
                    time.sleep(poll_interval)
                    continue
                else:
                    # Статус изменился на любой другой, можно продолжать
                    break
            except NoSuchElementException:
                # Элемент статуса "Синхронизируется" отсутствует — можно продолжать
                break
            except StaleElementReferenceException:
                # Короткая пауза и повторная попытка до таймаута
                time.sleep(poll_interval)
                continue

        # Если задан ожидаемый конечный результат, дожидаемся соответствующего статуса
        if token_expected in ("success", "insufficient"):
            # Сбрасываем дедлайн на ожидание конечного статуса
            deadline = time.time() + timeout_seconds
            while time.time() < deadline:
                try:
                    if token_expected == "success":
                        # Ищем статус Активная
                        try:
                            container = get_container()
                            status_el = container.find_element(
                                By.XPATH,
                                ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/STATUS/ACTIVE']",
                            )
                            if status_el.text.strip() == "Активная":
                                break
                        except NoSuchElementException:
                            pass
                    elif token_expected == "insufficient":
                        # Ищем статус Истекла (по тексту, без жёсткой привязки к translate-id)
                        try:
                            container = get_container()
                            expired_el = container.find_element(
                                By.XPATH, ".//span[contains(normalize-space(text()), 'Истекла')]"
                            )
                            if "Истекла" in expired_el.text:
                                break
                        except NoSuchElementException:
                            pass

                        # Возможен временный статус "Активная" — игнорируем и продолжаем ждать
                        try:
                            container = get_container()
                            active_temp = container.find_element(
                                By.XPATH,
                                ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/STATUS/ACTIVE']",
                            )
                            if active_temp.text.strip() == "Активная":
                                # Лог для наглядности, что видим временную активность
                                print(" - Обнаружен временный статус 'Активная' при ожидании 'Истекла' — продолжаем ожидание…")
                        except NoSuchElementException:
                            pass
                except StaleElementReferenceException:
                    pass
                time.sleep(poll_interval)

        # Ветвление проверок в зависимости от ожидаемого исхода
        if token_expected == "insufficient":
            # Подписка должна быть истекшей
            container = get_container()
            expired_el = container.find_element(By.XPATH, 
                ".//span[contains(normalize-space(text()), 'Истекла')]"
            )
            expired_text = expired_el.text.strip()
            assert "Истекла" in expired_text, f"Статус подписки: ожидалось 'Истекла', получено '{expired_text}'"
            print(" - Статус подписки: Истекла ✓")
            # Для истекшей подписки дополнительные проверки (период/цена/дата) может не отображаться или быть иными — завершаем
            return True, expired_text

        # По умолчанию (или token_expected == "success") проверяем, что подписка активна и валидируем поля
        # Проверяем статус "Активная"
        container = get_container()
        status_element = container.find_element(
            By.XPATH,
            ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/STATUS/ACTIVE']",
        )
        status_text = status_element.text.strip()
        assert (
            status_text == "Активная"
        ), f"Статус подписки: ожидалось 'Активная', получено '{status_text}'"
        print(" - Статус подписки: Активная ✓")

        # Проверяем период подписки (например, "на 365 дней")
        container = get_container()
        period_element = container.find_element(
            By.XPATH,
            ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/PERIOD/SUBSCRIPTION']",
        )
        period_text = period_element.text.strip()
        assert (
            "дней" in period_text or "день" in period_text
        ), f"Период подписки не содержит ожидаемый текст: '{period_text}'"
        print(f" - Период подписки: {period_text} ✓")

        # Проверяем цену (формат "XXX ₽/мес")
        container = get_container()
        price_element = container.find_element(
            By.XPATH, ".//span[contains(text(), '₽/мес')]"
        )
        price_text = price_element.text.strip()
        assert "₽/мес" in price_text, f"Цена подписки не в ожидаемом формате: '{price_text}'"
        print(f" - Цена подписки: {price_text} ✓")

        # Проверяем дату окончания (формат "до DD.MM.YYYY")
        container = get_container()
        end_date_element = container.find_element(
            By.XPATH,
            ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/END_DATE']",
        )
        end_date_text = end_date_element.text.strip()
        assert end_date_text.startswith("до ") and len(end_date_text) > 5, (
            f"Дата окончания в неверном формате: '{end_date_text}'"
        )
        print(f" - Дата окончания: {end_date_text} ✓")

        return True, status_text

    except Exception as e:
        print(f"Ошибка при проверке статуса подписки: {e}")
        return False, read_status()
