import datetime

from Src.Core.abstract_model import abstact_model
from Src.Core.validator import validator, argument_exception
from Src.Models.nomenclature_model import nomenclature_model
from Src.Models.range_model import range_model
from Src.Models.storage_model import storage_model


class transaction_model(abstact_model):
    """
    Модель складской транзакции (движение номенклатуры).

    Положительное значение означает поступление, отрицательное — списание.
    """

    # Единица измерения
    __range: range_model = None
    # Склад
    __storage: storage_model = None
    # Номенклатура
    __nomenclature: nomenclature_model = None
    # Оборот (+ поступление, - списание)
    __turn: float = 0.0
    # Период
    __period: datetime.datetime = None

    def __init__(self):
        """
        Инициализировать модель складской транзакции.
        """
        super().__init__()
        self.__range = None
        self.__storage = None
        self.__nomenclature = None
        self.__turn = 0.0
        self.__period = datetime.datetime.now()

    @property
    def range(self) -> range_model:
        """
        Единица измерения транзакции.
        """
        return self.__range

    @range.setter
    def range(self, value: range_model) -> None:
        """
        Установить единицу измерения транзакции.
        """
        validator.validate(value, range_model)
        self.__range = value

    @property
    def storage(self) -> storage_model:
        """
        Склад транзакции.
        """
        return self.__storage

    @storage.setter
    def storage(self, value: storage_model) -> None:
        """
        Установить склад транзакции.
        """
        validator.validate(value, storage_model)
        self.__storage = value

    @property
    def nomenclature(self) -> nomenclature_model:
        """
        Номенклатура транзакции.
        """
        return self.__nomenclature

    @nomenclature.setter
    def nomenclature(self, value: nomenclature_model) -> None:
        """
        Установить номенклатуру транзакции.
        """
        validator.validate(value, nomenclature_model)
        self.__nomenclature = value

    @property
    def turn(self) -> float:
        """
        Оборот (+ поступление, - списание).
        """
        return self.__turn

    @turn.setter
    def turn(self, source: float) -> None:
        """
        Установить ненулевой оборот.
        """
        validator.validate(source, (int, float))
        result = float(source)
        if result == 0:
            raise argument_exception("Значение = 0 !")
        self.__turn = result

    @property
    def value(self) -> float:
        """
        Совместимое имя оборота (равнозначно turn).
        """
        return self.__turn

    @value.setter
    def value(self, source: float) -> None:
        """
        Установить оборот через совместимое имя value.
        """
        self.turn = source

    @property
    def period(self) -> datetime.datetime:
        """
        Дата и время совершения транзакции.
        """
        return self.__period

    @period.setter
    def period(self, value: datetime.datetime) -> None:
        """
        Установить дату и время совершения транзакции.
        """
        if isinstance(value, str):
            text = value.strip()
            try:
                value = datetime.datetime.fromisoformat(text)
            except ValueError:
                parsed = None
                for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
                    try:
                        parsed = datetime.datetime.strptime(text, fmt)
                        break
                    except ValueError:
                        continue
                if parsed is None:
                    raise argument_exception(f"Некорректный формат даты периода: {value}")
                value = parsed

        validator.validate(value, (datetime.datetime, datetime.date))
        if isinstance(value, datetime.date) and not isinstance(value, datetime.datetime):
            self.__period = datetime.datetime.combine(value, datetime.time.min)
        else:
            self.__period = value

    def get_references(self) -> list:
        """
        Получить список ссылок на связанные сущности для индекса зависимостей.
        """
        refs = []
        if self.range is not None:
            refs.append(self.range)
        if self.storage is not None:
            refs.append(self.storage)
        if self.nomenclature is not None:
            refs.append(self.nomenclature)
        return refs
