# Точка входа в консоль (запуск линтера)

from models import (
    RequirementsDocument,
    ModelSpec,
    ModelField,
    EndpointSpec,
    EndpointRequest,
    EndpointResponse,
    RequestParam,
)
from parser import parse_source_code
from comparator import Comparator


def create_mock_requirements() -> RequirementsDocument:
    """Создаем эталонный контракт от аналитика"""
    return RequirementsDocument(
        feature_id="REQ-KTP-LVL-01",
        name="Система уровней тайных покупателей",
        models=[
            ModelSpec(
                entity_name="ShopperProfile",
                description="Профиль покупателя",
                fields=[
                    ModelField(name="shopper_id", type="uuid", required=True),
                    ModelField(name="current_level", type="string", required=True),
                    ModelField(
                        name="completed_checks_count", type="integer", required=True
                    ),
                    # ВНИМАНИЕ: Этого поля НЕТ в коде разработчика
                    ModelField(name="is_premium", type="boolean", required=True),
                ],
            )
        ],
        endpoints=[
            EndpointSpec(
                path="/api/v1/shoppers/{shopper_id}/upgrade",
                method="POST",
                # Специально берем только часть фразы, чтобы проверить вхождение (in)
                business_intent="Автоматически повысить уровень",
                request=EndpointRequest(
                    query_params=[
                        RequestParam(name="shopper_id", type="uuid", required=True),
                        # ВНИМАНИЕ: Этого параметра НЕТ в коде разработчика
                        RequestParam(
                            name="force_upgrade", type="boolean", required=False
                        ),
                    ]
                ),
                response=EndpointResponse(success_type="boolean"),
            )
        ],
    )


def main():
    print("=== ЭТАП 1: Загрузка требований ===")
    requirements = create_mock_requirements()
    print(
        "[OK] Требования (Requirements JSON) успешно загружены и провалидированы Pydantic.\n"
    )

    print("=== ЭТАП 2: Статический анализ кода (AST) ===")
    try:
        with open("tests/test_code.py", "r", encoding="utf-8") as file:
            source_text = file.read()
    except FileNotFoundError:
        print("[ОШИБКА] Файл test_code.py не найден.")
        return

    code_state = parse_source_code(source_text)
    print("[OK] Слепок реальности (Code State JSON) успешно сгенерирован.\n")

    print("=== ЭТАП 3: Верификация (Comparison Engine) ===")
    comparator = Comparator(requirements, code_state)
    report = comparator.compare()

    print("\n==================================================")
    print("           [ ОТЧЕТ О РАССИНХРОНИЗАЦИИ ]           ")
    print("==================================================")

    if not report:
        print(
            "✅ Идеальное совпадение! Архитектурных разрывов не найдено. Коммит разрешен."
        )
    else:
        for error in report:
            print(f"❌ {error}")
        print("--------------------------------------------------")
        print("СТАТУС: Обнаружены нарушения контракта. Слияние заблокировано.")
        print("==================================================")


if __name__ == "__main__":
    main()
