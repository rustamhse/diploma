from uuid import UUID


class ShopperProfile:
    shopper_id: UUID
    current_level: str
    completed_checks_count: int


@router.post("/api/v1/shoppers/{shopper_id}/upgrade")
def upgrade_shopper(shopper_id: UUID):
    """
    Автоматически повысить уровень тайного покупателя,
    если количество завершенных проверок удовлетворяет условиям нового грейда.
    """
    # Какая-то сложная бизнес-логика...
    return True
