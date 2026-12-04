from Src.Core.abstract_service import abstract_service
from Src.Logics.storage_manager import storage_manager
from Src.Logics.storage_reposity import storage_repository
from Src.Core.validator import validator
from Src.Core.abstract_error import abstract_error
from Src.Core.abstract_model import abstact_model


"""
Сервис для выполнения CRUD операций с набором доменных сущностей
"""
class crud_service(abstract_service, abstract_error):
    # Инстанс менеджера
    __manager:storage_manager = None
    # Инстант репозитория
    __repository:storage_repository = None

    def __init__(self, manager:storage_manager):
        super().__init__()
        validator.validate( manager, storage_manager )
        self.__manager = manager
        self.__repository = manager.repository


    """
    Добавить новую сущность
    """
    def add(self, type:str, item:abstact_model) -> bool: 
        pass

    """
    Проверить наличие сущности
    """
    def exists(self, type:str, unigue_code:str) -> bool:
        pass

    """
    Получить карточку сущности
    """
    def get(self, type:str, unigue_code:str)-> abstact_model:
        pass

    """
    Получить список сущностей для указаного типа
    """    
    def list(self, type:str) -> list[abstact_model]:
        types = self.__manager.domains().keys()
        if type not in types:
            self.set_exception(f"Не найден указанный тип {type} в хранилище!")
            return []

        return self.__manager.data[ type ]
        

    """
    Удалить сущность
    """    
    def delete(self, type:str, unigue_code:str) -> bool:
        pass

