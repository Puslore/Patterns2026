from Src.Core.abstract_model import abstact_model
from Src.Models.range_model import range_model
from Src.Models.storage_model import storage_model
from Src.Models.nomenclature_model import nomenclature_model
import datetime
from Src.Core.validator import argument_exception, validator

"""
Модель транзакции
"""
class transaction_model(abstact_model):
    # Единица измерения
    __range:range_model = None
    # Склад
    __storage:storage_model = None
    # Номенклатура
    __nomenclature:nomenclature_model = None
    # Оборот
    __turn:float = 0
    # Период
    __period: datetime.datetime

    def __init__(self):
        super().__init__()
   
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
    Единица измерения
    """
    @property
    def range(self) ->  range_model:
        return self.__range   

    @range.setter
    def range(self, source: range_model) -> None:
        validator.validate(source, range_model)
        self.__range = source


    """
    Склад
    """
    @property
    def storage(self) ->  storage_model:
        return self.__storage   

    @storage.setter
    def storage(self, source:storage_model) -> None:
        validator.validate(source, storage_model)
        self.__storage = source

    """
    Номенклатура
    """
    @property
    def nomenclature(self) -> nomenclature_model:
        return self.__nomenclature

    @nomenclature.setter
    def nomenclature(self, source:nomenclature_model) -> None:
        validator.validate(source, nomenclature_model)
        self.__nomenclature = source

    """
    Период
    """
    @property
    def period(self) -> datetime.datetime:
        return self.__period  

    @period.setter
    def period(self, source: datetime.datetime) -> None:
        validator.validate(source, datetime.datetime)
        self.__period = source
    

