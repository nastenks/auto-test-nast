# Централизованный каталог тестовых промокодов для параметризации тестов
# Поддерживаются два типа промокодов:
#  - trial (бесплатные дни доступа)
#  - discount (скидка в процентах)
# Поля:
#  - type: "trial" | "discount"
#  - code: строковое значение промокода, которое вводит пользователь
#  - free_days: количество бесплатных дней (для trial), 0 если не применимо
#  - discount_percent: процент скидки (для discount), 0 если не применимо

import random
from typing import Dict, List, Literal, TypedDict, Optional, Any

PromoType = Literal["trial", "discount"]

class Promo(TypedDict, total=False):
    # Обязательные поля
    type: PromoType
    code: str
    free_days: int
    discount_percent: int

    # Необязательные метаданные для расширенных проверок
    starts_at: str                 # ISO8601, когда промокод становится активным
    expires_at: str                # ISO8601, когда промокод истекает
    new_users_only: bool           # Доступен только новым пользователям


PROMO_CODES: Dict[str, Promo] = {
    # Trial-промокоды (бесплатные дни)
    # Короткий триал на 1 день — быстрый смоук‑тест даты следующего списания.
    "TRIAL_1_DAY": {
        "type": "trial",
        "code": "TRIAL1",
        "free_days": 1,
        "discount_percent": 0,
        "new_users_only": True,
    },
    # Базовый триал на 7 дней — распространённый срок для акций.
    "TRIAL_7_DAYS": {
        "type": "trial",
        "code": "TRIAL7",
        "free_days": 7,
        "discount_percent": 0,
        "new_users_only": True,
    },
    # Расширенный триал на 14 дней — проверка длинных периодов и отображения.
    "TRIAL_14_DAYS": {
        "type": "trial",
        "code": "TRIAL14",
        "free_days": 14,
        "discount_percent": 0,
        "new_users_only": True,
    },
    # Длинный триал на 30 дней — часто ограничивается только новыми пользователями.
    "TRIAL_30_DAYS": {
        "type": "trial",
        "code": "TRIAL30",
        "free_days": 30,
        "discount_percent": 0,
        # Пример ограничений
        "new_users_only": True,
    },

    # Промокоды на скидку (процент от суммы)
    # Минимальная скидка 1% — проверка форматирования итоговой цены и порогов.
    "DISCOUNT_1": {
        "type": "discount",
        "code": "SALE1",
        "free_days": 0,
        "discount_percent": 1,
        "new_users_only": False,
    },
    # Типовая скидка 10% — базовый позитивный сценарий.
    "DISCOUNT_10": {
        "type": "discount",
        "code": "SALE10",
        "free_days": 0,
        "discount_percent": 10,
        "new_users_only": False,
    },
    # Большая скидка 50% — проверка половинной стоимости и округлений.
    "DISCOUNT_50": {
        "type": "discount",
        "code": "SALE50",
        "free_days": 0,
        "discount_percent": 50,
        "new_users_only": False,
    },
    # Полная скидка 100% — эквивалент бесплатной подписки на период оплаты.
    "DISCOUNT_100": {
        "type": "discount",
        "code": "FREE100",
        "free_days": 0,
        "discount_percent": 100,
        "new_users_only": False,
    },

    # Негативные/граничные кейсы
    # Просроченный промокод — должен отклоняться после даты истечения.
    "EXPIRED_CODE": {
        "type": "discount",
        "code": "OLD2022",
        "free_days": 0,
        "discount_percent": 20,
        "expires_at": "2023-01-01T00:00:00Z",
        "new_users_only": False,
    },
    # Ещё не начавший действовать — должен отклоняться до даты начала.
    "NOT_YET_ACTIVE": {
        "type": "discount",
        "code": "FUTURE20",
        "free_days": 0,
        "discount_percent": 20,
        "starts_at": "2099-01-01T00:00:00Z",
        "new_users_only": False,
    },
    # Некорректная скидка >100% — негативный сценарий валидации.
    "OVER_100": {
        "type": "discount",
        "code": "BAD110",
        "free_days": 0,
        "discount_percent": 110,
        "new_users_only": False,
    },
    # Некорректная отрицательная скидка — негативный сценарий валидации.
    "NEGATIVE": {
        "type": "discount",
        "code": "NEG-10",
        "free_days": 0,
        "discount_percent": -10,
        "new_users_only": False,
    },
    # Исторически кейс для лимитов использования; сейчас без лимитов, обычная скидка 50%.
    "LIMITED_USES": {
        "type": "discount",
        "code": "LIMIT50",
        "free_days": 0,
        "discount_percent": 50,
        "new_users_only": False,
    },
    # Не существующий промокод — ввод рандомной строки, которой нет в БД/бэкенде.
    # Используется для проверки сообщения об ошибке "Промокод не найден" и отсутствия применения.
    "NON_EXISTENT": {
        "type": "discount",  # Тип для структуры; по факту код должен быть отклонён как неизвестный
        "code": "X9ZQ-INVALID-!@#-NOTEXIST",
        "free_days": 0,
        "discount_percent": 0,
        "new_users_only": False,
    },
}


def get_promo(key: str) -> Promo:
    """Возвращает промокод по ключу. Бросает KeyError, если ключ неизвестен."""
    if key not in PROMO_CODES:
        raise KeyError(
            f"Неизвестный ключ промокода '{key}'. Доступные ключи: {', '.join(sorted(PROMO_CODES.keys()))}"
        )
    return PROMO_CODES[key]


def keys() -> List[str]:
    """Возвращает список всех ключей промокодов."""
    return list(PROMO_CODES.keys())


def trials() -> Dict[str, Promo]:
    """Все trial-промокоды (с бесплатными днями)."""
    return {k: v for k, v in PROMO_CODES.items() if v["type"] == "trial"}


def discounts() -> Dict[str, Promo]:
    """Все промокоды со скидкой (в процентах)."""
    return {k: v for k, v in PROMO_CODES.items() if v["type"] == "discount"}


def random_promo(
    promo_type: Optional[PromoType] = None,
    exclude_keys: Optional[List[str]] = None,
    seed: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Возвращает случайный промокод с полными данными и ключом. Положительные и негативные кейсы
    участвуют в выборе по умолчанию. Если что-то нужно исключить — используйте exclude_keys.

    Зачем это нужно в тестах:
    - Мы передаём вызывающей функции не только данные промокода, но и *ключ* из каталога,
      чтобы в логах/репортах явно было видно, какой кейс упал.
    - Можно фильтровать по типу (trial/discount).

    Параметры:
    - promo_type: ограничить выбор только этим типом ("trial" или "discount").
    - exclude_keys: список ключей, которые нужно исключить из выбора (например, нестабильные кейсы,
      или если вы тестируете только позитивные сценарии).
    - seed: фиксировать random seed для воспроизводимости выбора.

    Возвращает:
    {
      "key": <ключ в PROMO_CODES>,
      "promo": <данные промокода (TypedDict Promo)>
    }
    """

    rng = random.Random(seed) if seed is not None else random

    # Стартовый набор ключей
    candidate_keys = list(PROMO_CODES.keys())

    # Фильтр по типу
    if promo_type is not None:
        candidate_keys = [k for k in candidate_keys if PROMO_CODES[k]["type"] == promo_type]

    # Фильтр по негативным кейсам
    if not include_negative:
        candidate_keys = [k for k in candidate_keys if k not in _NEGATIVE_KEYS]

    # Явные исключения
    if exclude_keys:
        exclude = set(exclude_keys)
        candidate_keys = [k for k in candidate_keys if k not in exclude]

    if not candidate_keys:
        raise ValueError("Нет доступных промокодов под заданные фильтры. Проверьте параметры random_promo().")

    key = rng.choice(candidate_keys)
    return {"key": key, "promo": PROMO_CODES[key]}
