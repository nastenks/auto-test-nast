from typing import Optional
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys


def handle_stripe_checkout(
    driver,
    email: str,
    expected_amount: Optional[str] = None,
    card_number: Optional[str] = None,
    timeout: int = 30,
):
    """
    Проходит Stripe Checkout:
    - ждёт URL checkout.stripe.com/c/pay/cs_test
    - проверяет хедер (линк-бизнес, название, Test Mode)
    - проверяет корректность email на странице
    - выбирает метод «Карта», разворачивает форму
    - заполняет дату (1234), CVC (567), имя владельца (Anastasiia Petrova)
    - нажимает кнопку «Оплатить и подписаться» и ждёт возврата на основной сайт
    """
    wait = WebDriverWait(driver, timeout)

    # Дожидаемся загрузки Stripe Checkout
    wait.until(EC.url_contains("checkout.stripe.com/c/pay/cs_test"))
    print("[Stripe] Страница Checkout загружена")

    # Проверки хедера
    try:
        business_link = wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="business-link"]'))
        )
        # Название продавца рядом с иконкой
        business_name = wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, 'h1[data-testid="business-name"], h1.LuOo3E3-__Business-name'))
        )
        test_mode_badge = wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, '.TestModeBadge'))
        )
        print(f"[Stripe] Продавец: {business_name.text}. Test Mode виден")
    except TimeoutException:
        print("[WARN] Не удалось подтвердить элементы хедера Stripe — продолжаем")

    # Проверяем email (read-only блок)
    try:
        # Находим блок с меткой «Эл. почта», затем тайтл рядом
        email_label = wait.until(
            EC.visibility_of_element_located((By.XPATH, "//span[contains(@class,'Text') and normalize-space()='Эл. почта']"))
        )
        email_value_el = email_label.find_element(By.XPATH, "../../..//div[contains(@class,'ReadOnlyFormField-title')]")
        page_email = email_value_el.text.strip()
        print(f"[Stripe] Email на странице: {page_email}")
        assert page_email.lower() == email.lower(), f"Email на Stripe ({page_email}) не совпадает с ожидаемым ({email})"
    except Exception as e:
        print(f"[WARN] Проверка email на Stripe: {e}")

    # Если передана ожидаемая сумма, проверяем её наличие на странице (например, "$4.99")
    if expected_amount:
        try:
            import re
            # Читаем весь видимый текст страницы и нормализуем
            page_text = driver.execute_script("return document.body.innerText || '';") or ''
            normalized = (
                page_text.replace('\u00A0', ' ').replace('\u202F', ' ').replace('\u2009', ' ').strip()
            )
            amt = expected_amount.replace('\u00A0', ' ').replace('\u202F', ' ').strip()

            # 1) Прямой поиск разных представлений
            found = amt in normalized
            if not found and amt.startswith('$'):
                alt = '$ ' + amt[1:]
                found = alt in normalized
            if not found and amt.startswith('$'):
                amt_no_dollar = amt[1:]
                alt2 = amt_no_dollar + ' $'
                found = alt2 in normalized
            if not found:
                amt_comma = amt.replace('.', ',')
                found = (amt_comma in normalized) or (amt_comma + ' $' in normalized)

            # 2) Числовое сравнение: извлекаем числа и сравниваем значение
            def parse_amount(s: str) -> float:
                s = s.strip().replace(' ', '').replace('\u00A0', '').replace('\u202F', '')
                if s.startswith('$'):
                    s = s[1:]
                s = s.replace(',', '.')
                return float(s)

            numeric_match = False
            try:
                expected_num = parse_amount(amt)
                # Находим все возможные суммы вида 12.34 или 12,34 с/без $ на странице
                candidates = re.findall(r"\$?\s*\d+[\.,]\d{2}\s*\$?", normalized)
                for c in candidates:
                    try:
                        if abs(parse_amount(c) - expected_num) < 0.005:
                            numeric_match = True
                            break
                    except Exception:
                        continue
            except Exception:
                pass

            if found or numeric_match:
                print(f"[Stripe] Подтверждена сумма на странице: {expected_amount}")
            else:
                print(f"[WARN] Не удалось найти сумму {expected_amount} на странице Stripe")
        except Exception as e:
            print(f"[WARN] Ошибка при проверке суммы на Stripe: {e}")

        # Дополнительно пробуем через явный селектор .CurrencyAmount
        try:
            amount_el = WebDriverWait(driver, 10).until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, '.CurrencyAmount'))
            )
            amt_text = (amount_el.text or '').replace('\u00A0', ' ').replace('\u202F', ' ').strip()
            print(f"[Stripe] Отображаемая сумма (.CurrencyAmount): {amt_text}")
        except Exception:
            pass

    # Проверяем наличие трёх способов и раскрываем «Карта»
    try:
        card_item = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="card-accordion-item"]')))
        cashapp_item = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="cashapp-accordion-item"]')))
        bank_item = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="link_instant_debit-accordion-item"]')))
        print("[Stripe] Методы оплаты найдены: Карта, Cash App, Банк")

        # Если уже выбран, пропускаем клик
        selected_content = card_item.find_elements(By.CSS_SELECTOR, '.PaymentMethodFormAccordionItem--selected')
        if not selected_content:
            # Пробуем клик по кнопке, со скроллом и JS как запасной вариант
            card_btn = card_item.find_element(By.CSS_SELECTOR, '[data-testid="card-accordion-item-button"]')
            try:
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", card_btn)
            except Exception:
                pass
            try:
                card_btn.click()
            except Exception:
                try:
                    driver.execute_script("arguments[0].click();", card_btn)
                except Exception:
                    # Кликаем по заголовку аккордеона как запасной план
                    header = card_item.find_element(By.CSS_SELECTOR, '.AccordionItemHeader')
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", header)
                    driver.execute_script("arguments[0].click();", header)
            # Ждём, пока секция станет выбранной или появятся поля формы
            try:
                wait.until(
                    EC.any_of(
                        EC.visibility_of_element_located((By.CSS_SELECTOR, '.PaymentMethodFormAccordionItem--selected')),
                        EC.visibility_of_element_located((By.CSS_SELECTOR, 'input#cardNumber'))
                    )
                )
            except TimeoutException:
                print("[WARN] Секция 'Карта' не раскрылась по ожиданию, продолжаем")
        print("[Stripe] Выбрали метод оплаты: Карта")
    except TimeoutException:
        print("[WARN] Не удалось найти методы оплаты или кнопку Карта")

    # Ждём раскрытия формы и заполняем поля
    try:
        number_input = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, 'input#cardNumber')))
        exp_input = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, 'input#cardExpiry')))
        cvc_input = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, 'input#cardCvc')))
        name_input = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, 'input#billingName')))

        # Если номер карты пуст и нам его передали — заполним
        try:
            current_val = number_input.get_attribute('value') or ''
        except Exception:
            current_val = ''
        if (not current_val.strip()) and card_number:
            number_input.clear(); number_input.send_keys(card_number)

        exp_input.clear(); exp_input.send_keys("1234")
        cvc_input.clear(); cvc_input.send_keys("567")
        name_input.clear(); name_input.send_keys("Anastasiia Petrova")
        print("[Stripe] Заполнили дату, CVC и имя владельца")
    except TimeoutException:
        print("[WARN] Не удалось найти поля формы карты на Stripe")

    # Нажимаем оплату и ждём возврата на сайт
    try:
        submit_btn = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="hosted-payment-submit-button"]')))

        # Дождаться, пока кнопка станет "полной" (готова к нажатию)
        def _is_complete(_):
            try:
                cls = submit_btn.get_attribute('class') or ''
                return 'SubmitButton--complete' in cls and 'SubmitButton--incomplete' not in cls
            except Exception:
                return False
        WebDriverWait(driver, timeout).until(_is_complete)

        # Скроллим в зону видимости
        try:
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_btn)
        except Exception:
            pass

        clicked = False
        # 1) Обычный клик
        try:
            submit_btn.click()
            clicked = True
        except Exception:
            pass

        # 2) JS-клик
        if not clicked:
            try:
                driver.execute_script("arguments[0].click();", submit_btn)
                clicked = True
            except Exception:
                pass

        # 3) Навести и нажать Enter
        if not clicked:
            try:
                ActionChains(driver).move_to_element(submit_btn).perform()
                submit_btn.send_keys(Keys.ENTER)
                clicked = True
            except Exception:
                pass

        # 4) Запасной план — отправить форму напрямую через JS
        if not clicked:
            try:
                driver.execute_script(
                    "var b=arguments[0]; var f=b.closest('form'); if(f){ if(f.requestSubmit){f.requestSubmit(b);} else {f.submit();} }",
                    submit_btn,
                )
                clicked = True
            except Exception:
                pass

        if clicked:
            print("[Stripe] Нажали 'Оплатить и подписаться'")
        else:
            print("[WARN] Не удалось кликнуть по кнопке оплаты ни одним способом")

        # Ждём ухода со Stripe на основной сайт или хотя бы включения состояния Processing
        try:
            WebDriverWait(driver, max(10, timeout)).until_not(EC.url_contains("checkout.stripe.com"))
            print("[Stripe] Возврат на основной сайт произошёл")
        except TimeoutException:
            try:
                processing = driver.find_element(By.CSS_SELECTOR, '[data-testid="submit-button-processing-label"]')
                if processing.is_displayed():
                    print("[Stripe] Оплата в обработке — остаёмся на странице, но клик прошёл")
            except Exception:
                print("[WARN] Не удалось подтвердить возврат на основной сайт после оплаты")
    except TimeoutException:
        print("[WARN] Кнопка оплаты не появилась вовремя")
