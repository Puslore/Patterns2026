from Src.Core.validator import validator, operation_exception, argument_exception
from Src.Core.abstract_dto import abstract_dto
import datetime
from Src.Models.transaction_model import transaction_model


"""
Dto для описания транзакции
"""
class transaction_dto(abstract_dto):
    # Единица измерения
    __range_code:str = ""
    # Склад
    __storage_code:str = ""
    # Номенклатура
    __nomenclature_code:str = ""
    # Оборот
    __turn:float 
    # Период
    __period: datetime.datetime
    # Код
    __unique_code: str = ""

    def __init__(self):
        super().__init__()

    """
    Код
    """
    @property
    def unique_code(self) -> str:
        return self.__unique_code

    @unique_code.setter
    def unique_code(self, value: str) -> None:
        self.__unique_code = value.strip()


    """
    Код единицы измерения
    """
    @property
    def range_code(self) -> str:
        return self.__range_code   

    @range_code.setter
    def range_code(self, source:str) -> None:
        validator.validate(source, str)
        self.__range_code = source.strip() 

    """
    Код склада
    """
    @property
    def storage_code(self) -> str:
        return self.__storage_code

    @storage_code.setter
    def storage_code(self, source:str) -> None:
        validator.validate(source, str)
        self.__storage_code = source.strip()


    """
    Код номенклатуры
    """
    @property
    def nomenclature_code(self) -> str:
        return self.__nomenclature_code    


    @nomenclature_code.setter
    def nomenclature_code(self, source:str ) -> None:
        validator.validate( source, str)
        self.__nomenclature_code = source.strip()

    """
    Оборот
    """
    @property
    def turn(self) -> float:
        return self.__turn   

    @turn.setter
    def turn(self, source:float) -> None:
        validator.validate(source, float)
        if source == 0:
               raise argument_exception("Значение = 0 !")
        self.__turn = source

    """
    Период
    """
    @property
    def period(self) -> datetime.datetime:
        return self.__period    


    @period.setter
    def period(self, source:datetime.datetime) -> None:
        self.__period = source


    """
    Фабричный метод создания DTO из доменной модели
    """
    def from_domain_model(self, source: transaction_model) -> "transaction_dto":
        validator.validate(source, transaction_model)
            
        dto = transaction_dto()
        dto.unique_code = source.unique_code
        dto.period = source.period
        dto.nomenclature_code = source.nomenclature.unique_code
        dto.storage_code = source.storage.unique_code
        dto.range_code = source.range.unique_code
        dto.turn = source.turn
        return dto
    
    """
    Выполнить маппинг в доменную модель
    """
    def mapping(self, cache: dict) -> transaction_model:
        super().mapping(cache)
    
        domain = transaction_model()
        domain.unique_code = self.unique_code
        domain.turn = self.turn
        domain.period = self.period

        # Номенклатура
        if self.nomenclature_code not in cache.keys():
                    raise operation_exception(f"Невозможно получить объект с кодом {self.nomenclature_code} из хранилища. Тип {type(domain.nomenclature)}.")
        domain.nomenclature = cache[ self.nomenclature_code ]

        # Единица измерения
        if self.range_code not in cache.keys():
                    raise operation_exception(f"Невозможно получить объект с кодом {self.range_code} из хранилища. Тип {type(domain.range)}.")
        domain.range = cache[ self.range_code ]
        
        # Склад 
        if self.storage_code not in cache.keys():
                    raise operation_exception(f"Невозможно получить объект с кодом {self.storage_code} из хранилища. Тип {type(domain.storage)}.")
        domain.storage = cache[ self.storage_code ]
        

        cache[ domain.unique_code ] = domain
        return domain
    
    
    """
    Фабричный метод создания DTO из словаря
    """
    def from_dict(self, source: dict) -> "transaction_dto":
        validator.validate(source, dict)
    
        dto = transaction_dto()
        dto.unique_code = self.try_get_value("unique_code", source)
        dto.value = self.try_get_value("value", source)
        dto.period = self.try_get_value("period", source)
        dto.storage_code = self.try_get_value("storage_code", source)
        dto.range_code = self.try_get_value("range_code", source)
        dto.nomenclature_code =  self.try_get_value("nomenclature_code", source)
        
        return dto    