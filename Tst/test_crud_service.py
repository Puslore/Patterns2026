from Src.Logics.storage_manager import storage_manager
from Src.Models.settings_model import settings_model
from Src.Logics.crud_service import crud_service

"""
Проверить метод list сервиса grud_service
"""
def test_get_list_crud_setvice():
    # Подготовка
    settings = settings_model()
    manager = storage_manager(settings)
    manager.build()
    service = crud_service( manager )

    # Действие
    result = service.list ( manager.range_key() )

    # Проверки
    assert len(result) > 0