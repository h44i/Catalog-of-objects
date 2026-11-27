"""Предметная модель авиационной детали."""

from dataclasses import dataclass
from datetime import date

from aviation.errors import Invalid_Item_Error


def check_text(value, field: str) -> None:
    """Проверяет, что значение является непустой строкой."""
    if not isinstance(value, str) or value.strip() == "":
        raise Invalid_Item_Error(f"{field} должен быть непустой строкой: {value!r}")


@dataclass(frozen=True)
class Part:
    """Неизменяемая сущность авиационной детали с проверкой инвариантов при создании."""

    id: str
    name: str
    category: str
    year: int
    manufacturer: str
    resource_hours: int

    def __post_init__(self) -> None:
        """Валидирует поля детали сразу после инициализации."""
        check_text(self.id, "id")
        check_text(self.name, "name")
        check_text(self.category, "category")
        check_text(self.manufacturer, "manufacturer")

        this_year = date.today().year
        if type(self.year) is not int or not 1 <= self.year <= this_year:
            raise Invalid_Item_Error(f"year должен быть от 1 до {this_year}: {self.year!r}")

        if type(self.resource_hours) is not int or self.resource_hours < 1:
            raise Invalid_Item_Error(
                f"resource_hours должен быть целым числом больше 0: {self.resource_hours!r}"
            )
