from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from aviation.errors import Invalid_Item_Error
from aviation.models import Part


def test_valid_part():
    part = Part("p1", "Топливный насос", "двигатель", 2015, "ОДК", 20000)

    assert part.id == "p1"
    assert part.name == "Топливный насос"
    assert part.category == "двигатель"
    assert part.year == 2015
    assert part.manufacturer == "ОДК"
    assert part.resource_hours == 20000


# один тест запускается несколько раз, с каждым набором данных из списка
@pytest.mark.parametrize(
    "part_id, name, category, year, manufacturer, resource_hours",
    [
        ("", "Деталь", "шасси", 2015, "ОДК", 1000),  # пустой id
        ("p1", "   ", "шасси", 2015, "ОДК", 1000),  # название из пробелов
        ("p1", "Деталь", "", 2015, "ОДК", 1000),  # пустая категория
        ("p1", "Деталь", "шасси", 2015, "", 1000),  # пустой производитель
        (123, "Деталь", "шасси", 2015, "ОДК", 1000),  # id не строка
        ("p1", "Деталь", "шасси", 0, "ОДК", 1000),  # год 0
        ("p1", "Деталь", "шасси", date.today().year + 1, "ОДК", 1000),  # год из будущего
        ("p1", "Деталь", "шасси", "2015", "ОДК", 1000),  # год строкой
        ("p1", "Деталь", "шасси", 2015, "ОДК", 0),  # ресурс 0 часов
        ("p1", "Деталь", "шасси", 2015, "ОДК", 10.5),  # дробный ресурс
        ("p1", "Деталь", "шасси", 2015, "ОДК", True),  # True вместо числа
    ],
)
def test_invalid_part(part_id, name, category, year, manufacturer, resource_hours):
    with pytest.raises(Invalid_Item_Error):
        Part(part_id, name, category, year, manufacturer, resource_hours)


def test_part_cannot_be_changed():
    part = Part("p1", "Топливный насос", "двигатель", 2015, "ОДК", 20000)

    # frozen=True: поле нельзя изменить после создания
    with pytest.raises(FrozenInstanceError):
        part.resource_hours = -5
