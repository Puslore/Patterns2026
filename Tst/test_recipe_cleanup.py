import pytest

import main
from Src.Logics.logger_service import logger_service
from Src.Models.group_model import group_model
from Src.Models.nomenclature_model import nomenclature_model
from Src.Models.range_model import range_model
from Src.Models.receipt_model import receipt_model


@pytest.fixture
def client():
    """Создать тестовый HTTP-клиент приложения и очистить журнал логов."""
    main.app_settings_manager.settings.first_start = True
    main.app_storage_manager.build()
    logger_service().clear()
    return main.api.test_client()


def _create_nomenclature(client, name: str) -> str:
    """Создать номенклатуру через API и вернуть ее уникальный код."""
    group_code = client.get("/api/entity/group_model").json()[0]["unique_code"]
    range_code = client.get("/api/entity/range_model").json()[0]["unique_code"]
    response = client.post(
        "/api/entity/nomenclature_model",
        json={"name": name, "group_code": group_code, "range_code": range_code},
    )
    assert response.status_code == 201
    return response.json()["unique_code"]


def _create_receipt(client, name: str, nomenclature_code: str) -> str:
    """Создать рецепт с указанной номенклатурой через API и вернуть его код."""
    response = client.post(
        "/api/entity/receipt_model",
        json={"name": name, "comments": "Демонстрационный рецепт", "items": [nomenclature_code]},
    )
    assert response.status_code == 201
    return response.json()["unique_code"]


def test_remove_nomenclature_receipt_model_removes_all_matching_rows():
    """
    Удаление номенклатуры из модели рецепта убирает все строки состава,
    ссылающиеся на эту номенклатуру, и возвращает их количество.
    """
    group = group_model.create("Тестовая группа")
    unit = range_model.create_gram()
    nomenclature = nomenclature_model.create_ingredient("Тестовый продукт", group, unit)

    receipt = receipt_model()
    receipt.name = "Тестовый рецепт"
    receipt.add(nomenclature)
    receipt.add(nomenclature)

    assert receipt.remove_nomenclature(nomenclature) == 2
    assert receipt.items == []
    assert receipt.remove_nomenclature(nomenclature) == 0


def test_delete_nomenclature_removes_it_from_all_receipts_and_writes_logs(client):
    """
    Удаление номенклатуры очищает ее из состава каждого рецепта,
    сохраняет сами рецепты и записывает операцию очистки в журнал.
    """
    nomenclature_name = "Номенклатура для двух рецептов"
    nomenclature_code = _create_nomenclature(client, nomenclature_name)
    first_receipt_code = _create_receipt(client, "Первый рецепт с номенклатурой", nomenclature_code)
    second_receipt_code = _create_receipt(client, "Второй рецепт с номенклатурой", nomenclature_code)

    delete_response = client.delete(f"/api/entity/nomenclature_model/{nomenclature_code}")
    assert delete_response.status_code == 200
    assert delete_response.json() == {"result": True}

    for receipt_code in (first_receipt_code, second_receipt_code):
        receipt_response = client.get(f"/api/entity/receipt_model/{receipt_code}")
        assert receipt_response.status_code == 200
        assert receipt_response.json()["items"] == []

    cleanup_logs = [item for item in logger_service().logs if item.subsystem == "recipe_cleanup"]
    assert len(cleanup_logs) == 2
    assert any(nomenclature_name in item.message and "Первый рецепт с номенклатурой" in item.message
               for item in cleanup_logs)
    assert any(nomenclature_name in item.message and "Второй рецепт с номенклатурой" in item.message
               for item in cleanup_logs)


def test_delete_nomenclature_without_recipe_links_logs_cleanup_check(client):
    """
    Удаление номенклатуры, отсутствующей в рецептах, проходит успешно
    и фиксирует в журнале результат проверки состава рецептов.
    """
    nomenclature_name = "Номенклатура без рецепта"
    nomenclature_code = _create_nomenclature(client, nomenclature_name)

    delete_response = client.delete(f"/api/entity/nomenclature_model/{nomenclature_code}")
    assert delete_response.status_code == 200

    cleanup_logs = [item for item in logger_service().logs if item.subsystem == "recipe_cleanup"]
    assert len(cleanup_logs) == 1
    assert "не входит в состав рецептов" in cleanup_logs[0].message


def test_delete_nomenclature_with_transaction_link_keeps_recipe_unchanged(client):
    """
    Номенклатура, связанная со складской транзакцией, не удаляется.
    Рецепт при этом остается без изменений, так как очистка не должна выполняться
    для операции, которая будет отклонена.
    """
    nomenclature = next(
        item for item in client.get("/api/entity/nomenclature_model").json()
        if item["name"] == "Свёкла"
    )
    nomenclature_code = nomenclature["unique_code"]
    receipt_code = _create_receipt(client, "Рецепт со свеклой", nomenclature_code)

    delete_response = client.delete(f"/api/entity/nomenclature_model/{nomenclature_code}")
    assert delete_response.status_code == 409

    receipt_response = client.get(f"/api/entity/receipt_model/{receipt_code}")
    assert receipt_response.status_code == 200
    assert receipt_response.json()["items"] == [nomenclature_code]
