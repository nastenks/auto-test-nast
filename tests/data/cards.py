# Централизованный каталог тестовых банковских карт для параметризации тестов
# Здесь перечислены публичные тестовые номера, предоставляемые платёжными провайдерами

from typing import Dict

# Поле expected может принимать значения: "success" (успех) или "insufficient" (недостаточно средств)
CARDS: Dict[str, Dict[str, object]] = {
    # Карты с 3‑D Secure — успешная оплата
    "VISA_3DS_OK": {"number": "4242424242424242", "scheme": "visa", "three_ds": True, "expected": "success", "token_expected": "success"},
    "MC_3DS_OK": {"number": "5555555555554444", "scheme": "mastercard", "three_ds": True, "expected": "success", "token_expected": "success"},
    "MIR_3DS_OK": {"number": "2200000000000004", "scheme": "mir", "three_ds": True, "expected": "success", "token_expected": "success"},

    # Карты с 3‑D Secure — недостаточно средств
    "VISA_3DS_no_money": {"number": "4012888888881881", "scheme": "visa", "three_ds": True, "expected": "insufficient", "token_expected": None},
    "MC_3DS_no_money": {"number": "5105105105105100", "scheme": "mastercard", "three_ds": True, "expected": "insufficient", "token_expected": None},
    "MIR_3DS_no_money": {"number": "2202202202202200", "scheme": "mir", "three_ds": True, "expected": "insufficient", "token_expected": None},

    # Карты без 3‑D Secure — успешная оплата
    "VISA_NO3DS_OK": {"number": "4000000000003055", "scheme": "visa", "three_ds": False, "expected": "success", "token_expected": "success"},
    "MC_NO3DS_OK": {"number": "5205000000003055", "scheme": "mastercard", "three_ds": False, "expected": "success", "token_expected": "success"},
    "MIR_NO3DS_OK": {"number": "2202000000003055", "scheme": "mir", "three_ds": False, "expected": "success", "token_expected": "success"},

    # Карты без 3‑D Secure — платеж 11руб успешен, но по токену недостаточно средств
    "VISA_NO3DS_11rub": {"number": "4111111111111111", "scheme": "visa", "three_ds": False, "expected": "success", "token_expected": "insufficient"},
    "MC_NO3DS_11rub": {"number": "5200828282828210", "scheme": "mastercard", "three_ds": False, "expected": "success", "token_expected": "insufficient"},
    "MIR_NO3DS_11rub": {"number": "2200000022222222", "scheme": "mir", "three_ds": False, "expected": "success", "token_expected": "insufficient"},

    # Карты без 3‑D Secure — прямой отказ (недостаточно средств)
    "VISA_NO3DS_no_money": {"number": "4000056655665556", "scheme": "visa", "three_ds": False, "expected": "insufficient", "token_expected": None},
    "MC_NO3DS_no_money": {"number": "5404000000000043", "scheme": "mastercard", "three_ds": False, "expected": "insufficient", "token_expected": None},
    "MIR_NO3DS_no_money": {"number": "2203000000000043", "scheme": "mir", "three_ds": False, "expected": "insufficient", "token_expected": None},
}


def get_card(key: str) -> Dict[str, object]:
    if key not in CARDS:
        raise KeyError(f"Неизвестный ключ карты '{key}'. Доступные ключи: {', '.join(sorted(CARDS.keys()))}")
    return CARDS[key]


def keys():
    return list(CARDS.keys())


def keys_no3ds_ok():
    """
    Возвращает только ключи карт без 3‑D Secure с успешным сценарием — *_NO3DS_OK.
    Явно фильтруем по суффиксу, чтобы избежать случайного включения других карт.
    """
    return [k for k in CARDS.keys() if k.endswith("NO3DS_OK")]


def keys_3ds_ok():
    """
    Возвращает только ключи карт с 3‑D Secure и успешной оплатой — *_3DS_OK.
    """
    return [k for k in CARDS.keys() if k.endswith("_3DS_OK")]


def keys_no3ds_11rub():
    """
    Возвращает только ключи карт без 3‑D Secure для сценария 11 руб — *_NO3DS_11rub.
    """
    return [k for k in CARDS.keys() if k.endswith("_NO3DS_11rub")]
