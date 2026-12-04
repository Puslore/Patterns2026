from Src.Core.abstract_observabile import abstract_observabile
from Src.Core.event_type import event_type
from Src.Core.log_level_enum import log_level_enum
from Src.Core.validator import validator
from Src.Logics.observer import observer
from Src.Logics.storage_manager import storage_manager
from Src.Models.nomenclature_model import nomenclature_model
from Src.Models.receipt_model import receipt_model


class recipe_cleanup_service(abstract_observabile):
    """Наблюдатель, очищающий состав рецептов при удалении номенклатуры."""

    # Хранилище доменных сущностей
    __storage: storage_manager = None

    def __init__(self, storage: storage_manager):
        """Сохранить хранилище и подписаться на события удаления номенклатуры."""
        validator.validate(storage, storage_manager)
        self.__storage = storage
        observer.add(self)

    @property
    def storage(self) -> storage_manager:
        """Хранилище, в котором выполняется очистка состава рецептов."""
        return self.__storage

    @storage.setter
    def storage(self, value: storage_manager) -> None:
        """Установить хранилище для последующей очистки рецептов."""
        validator.validate(value, storage_manager)
        self.__storage = value

    def handler(self, event_types: str, params: object = None) -> None:
        """Обработать событие удаления номенклатуры."""
        if event_types != event_type.delete_nomenclature():
            return

        nomenclature = params.get("nomenclature") if isinstance(params, dict) else params
        if isinstance(nomenclature, nomenclature_model):
            self.cleanup(nomenclature)

    def can_cleanup(self, owners: list) -> bool:
        """Проверить, что все ссылки на номенклатуру ведут из рецептов."""
        validator.validate(owners, list)
        return all(isinstance(owner, receipt_model) for owner in owners)

    def cleanup(self, nomenclature: nomenclature_model) -> int:
        """Удалить номенклатуру из состава всех рецептов и вернуть число удаленных строк."""
        validator.validate(nomenclature, nomenclature_model)
        recipes = self.__storage.data.get(storage_manager.receipt_key(), [])
        removed_count = 0

        for recipe in recipes:
            removed = recipe.remove_nomenclature(nomenclature)
            if removed <= 0:
                continue

            removed_count += removed
            observer.create(event_type.recipe_cleanup(), {
                "subsystem": "recipe_cleanup",
                "level": log_level_enum.INFO,
                "message": (
                    f"Номенклатура '{nomenclature.name}' удалена из рецепта "
                    f"'{recipe.name}' (строк: {removed})"
                )
            })

        if removed_count == 0:
            observer.create(event_type.recipe_cleanup(), {
                "subsystem": "recipe_cleanup",
                "level": log_level_enum.INFO,
                "message": f"Номенклатура '{nomenclature.name}' не входит в состав рецептов"
            })

        return removed_count
