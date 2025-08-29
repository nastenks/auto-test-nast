from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
import time
from typing import Optional, Tuple


# === Общие хелперы ===
def _get_container(subscription_info):
    """Возвращает актуальный контейнер с защитой от stale."""
    driver = getattr(subscription_info, "_parent", None)
    try:
        return driver.find_element(By.TAG_NAME, "app-profile-subscription-status-info") if driver else subscription_info
    except Exception:
        return subscription_info


def _read_status(subscription_info) -> str:
    """Возвращает текущий статус по DOM: 'Активная' | 'Истекла' | 'Синхронизируется' | 'unknown'"""
    try:
        container = _get_container(subscription_info)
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


def _wait_until_not_in_process(subscription_info, timeout_seconds: int = 60, poll_interval: float = 0.5):
    """Ждёт, пока статус перестанет быть 'Синхронизируется'."""
    in_process_xpath = ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/STATUS/IN_PROCESS']"
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        try:
            container = _get_container(subscription_info)
            in_process_el = container.find_element(By.XPATH, in_process_xpath)
            status_text = in_process_el.text.strip()
            if status_text == "Синхронизируется":
                time.sleep(poll_interval)
                continue
            else:
                break
        except NoSuchElementException:
            break
        except StaleElementReferenceException:
            time.sleep(poll_interval)
            continue


# === Новые функции: успех и истечение ===
def check_subscription_active(subscription_info, timeout_seconds: int = 60, poll_interval: float = 0.5) -> Tuple[bool, str]:
    """
    Дожидается конечного статуса "Активная" и валидирует ключевые поля (период, цена, дата окончания).
    Возвращает (ok, final_status).
    """
    try:
        _wait_until_not_in_process(subscription_info, timeout_seconds, poll_interval)
        # Ждём активный статус
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            try:
                container = _get_container(subscription_info)
                status_el = container.find_element(
                    By.XPATH,
                    ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/STATUS/ACTIVE']",
                )
                if status_el.text.strip() == "Активная":
                    break
            except NoSuchElementException:
                pass
            except StaleElementReferenceException:
                pass
            time.sleep(poll_interval)

        # Проверяем статус "Активная"
        container = _get_container(subscription_info)
        status_element = container.find_element(
            By.XPATH,
            ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/STATUS/ACTIVE']",
        )
        status_text = status_element.text.strip()
        assert status_text == "Активная", f"Статус подписки: ожидалось 'Активная', получено '{status_text}'"
        print(" - Статус подписки: Активная ✓")

        # Проверяем период
        container = _get_container(subscription_info)
        period_element = container.find_element(
            By.XPATH,
            ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/PERIOD/SUBSCRIPTION']",
        )
        period_text = period_element.text.strip()
        assert ("дней" in period_text or "день" in period_text), f"Период подписки не содержит ожидаемый текст: '{period_text}'"
        print(f" - Период подписки: {period_text} ✓")

        # Проверяем цену
        container = _get_container(subscription_info)
        price_element = container.find_element(By.XPATH, ".//span[contains(text(), '₽/мес')]")
        price_text = price_element.text.strip()
        assert "₽/мес" in price_text, f"Цена подписки не в ожидаемом формате: '{price_text}'"
        print(f" - Цена подписки: {price_text} ✓")

        # Проверяем дату окончания
        container = _get_container(subscription_info)
        end_date_element = container.find_element(
            By.XPATH,
            ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/END_DATE']",
        )
        end_date_text = end_date_element.text.strip()
        assert end_date_text.startswith("до ") and len(end_date_text) > 5, f"Дата окончания в неверном формате: '{end_date_text}'"
        print(f" - Дата окончания: {end_date_text} ✓")

        return True, status_text
    except Exception as e:
        print(f"Ошибка при проверке статуса подписки (active): {e}")
        return False, _read_status(subscription_info)


def check_subscription_expired(subscription_info, timeout_seconds: int = 60, poll_interval: float = 0.5) -> Tuple[bool, str]:
    """
    Дожидается конечного статуса "Истекла". Возвращает (ok, final_status).
    При ожидании допускает временный статус "Активная".
    """
    try:
        _wait_until_not_in_process(subscription_info, timeout_seconds, poll_interval)
        # Ждём 'Истекла'
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            try:
                container = _get_container(subscription_info)
                expired_el = container.find_element(By.XPATH, ".//span[contains(normalize-space(text()), 'Истекла')]")
                if "Истекла" in expired_el.text:
                    break
            except NoSuchElementException:
                # Возможен временный активный статус — игнорируем
                try:
                    container = _get_container(subscription_info)
                    active_temp = container.find_element(
                        By.XPATH,
                        ".//span[@data-translate-id='firebase-ru/PROFILE/PROFILE_SUBSCRIPTIONS_STATUS_INFO/CENTRAL_BLOCK/STATUS/ACTIVE']",
                    )
                    if active_temp.text.strip() == "Активная":
                        print(" - Обнаружен временный статус 'Активная' при ожидании 'Истекла' — продолжаем ожидание…")
                except NoSuchElementException:
                    pass
            except StaleElementReferenceException:
                pass
            time.sleep(poll_interval)

        # Проверяем, что действительно 'Истекла'
        container = _get_container(subscription_info)
        expired_el = container.find_element(By.XPATH, ".//span[contains(normalize-space(text()), 'Истекла')]")
        expired_text = expired_el.text.strip()
        assert "Истекла" in expired_text, f"Статус подписки: ожидалось 'Истекла', получено '{expired_text}'"
        print(" - Статус подписки: Истекла ✓")
        return True, expired_text
    except Exception as e:
        print(f"Ошибка при проверке статуса подписки (expired): {e}")
        return False, _read_status(subscription_info)


# === Обратная совместимость: старая функция-обёртка ===
def check_subscription_status_in_profile(subscription_info, token_expected: Optional[str] = None) -> Tuple[bool, str]:
    """
    Старая функция для совместимости. Делегирует в новые функции:
      - token_expected == "insufficient" -> check_subscription_expired
      - иначе -> check_subscription_active
    """
    if token_expected == "insufficient":
        return check_subscription_expired(subscription_info)
    # По умолчанию ждём успех
    return check_subscription_active(subscription_info)
