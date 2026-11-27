import pytest

from aviation.catalog import Catalog
from aviation.errors import Duplicate_Id_Error, Invalid_Item_Error, Item_Not_Found_Error
from aviation.models import Part


# помощник: деталь со значениями по умолчанию, указываешь только то, что отличается
def make_part(part_id="p1", name="Топливный насос", category="двигатель", year=2015,
              manufacturer="ОДК", resource_hours=20000):
    return Part(part_id, name, category, year, manufacturer, resource_hours)


# ---------- добавление, получение, удаление ----------


def test_add_and_get():
    catalog = Catalog()
    part = make_part("p1")

    catalog.add(part)

    assert len(catalog) == 1
    assert "p1" in catalog
    assert catalog.get("p1") == part


def test_remove():
    catalog = Catalog()
    catalog.add(make_part("p1"))

    catalog.remove("p1")

    assert len(catalog) == 0
    assert "p1" not in catalog


def test_remove_missing():
    catalog = Catalog()

    with pytest.raises(Item_Not_Found_Error):
        catalog.remove("нет-такой")


def test_get_missing():
    catalog = Catalog()

    with pytest.raises(Item_Not_Found_Error):
        catalog.get("нет-такой")


# ---------- дубликат и неверные объекты ----------


def test_duplicate_id():
    catalog = Catalog()
    first = make_part("p1", name="Первая")
    catalog.add(first)

    with pytest.raises(Duplicate_Id_Error):
        catalog.add(make_part("p1", name="Вторая"))

    # в каталоге осталась первая деталь
    assert len(catalog) == 1
    assert catalog.get("p1") == first


def test_add_not_a_part():
    catalog = Catalog()

    with pytest.raises(Invalid_Item_Error):
        catalog.add({"id": "p1", "name": "Словарь, а не деталь"})

    assert len(catalog) == 0


def test_invalid_part_never_reaches_catalog():
    catalog = Catalog()

    # ошибка возникает ещё при создании детали, до вызова add
    with pytest.raises(Invalid_Item_Error):
        catalog.add(make_part(resource_hours=0))

    assert len(catalog) == 0


# ---------- поиск ----------


def test_find_by_category():
    catalog = Catalog()
    catalog.add(make_part("p1", category="двигатель"))
    catalog.add(make_part("p2", category="шасси"))
    catalog.add(make_part("p3", category="двигатель"))

    found = catalog.find_by_category("двигатель")

    assert [part.id for part in found] == ["p1", "p3"]
    assert catalog.find_by_category("авионика") == []


def test_find_by_name_ignores_case():
    catalog = Catalog()
    catalog.add(make_part("p1", name="Топливный насос"))
    catalog.add(make_part("p2", name="Насос гидросистемы"))
    catalog.add(make_part("p3", name="Датчик давления"))

    assert [part.id for part in catalog.find_by_name("ТОПЛИВНЫЙ")] == ["p1"]
    # поиск по части названия, в любом регистре
    assert [part.id for part in catalog.find_by_name("насос")] == ["p1", "p2"]
    assert catalog.find_by_name("нет такой") == []


def test_search_returns_copy():
    catalog = Catalog()
    catalog.add(make_part("p1", category="двигатель"))

    found = catalog.find_by_category("двигатель")
    found.clear()  # меняем полученный список

    # каталог от этого не изменился
    assert len(catalog) == 1
    assert len(catalog.find_by_category("двигатель")) == 1


# ---------- порядок итерации ----------


def test_iteration_order_is_insertion_order():
    catalog = Catalog()
    catalog.add(make_part("c"))
    catalog.add(make_part("a"))
    catalog.add(make_part("b"))

    # порядок добавления, а не по алфавиту
    assert [part.id for part in catalog] == ["c", "a", "b"]

    # удалённая и снова добавленная деталь встаёт в конец
    catalog.remove("c")
    catalog.add(make_part("c"))
    assert [part.id for part in catalog] == ["a", "b", "c"]


def test_remove_inside_loop():
    catalog = Catalog()
    catalog.add(make_part("p1"))
    catalog.add(make_part("p2"))

    # перебор идёт по копии, поэтому удаление внутри цикла не ломает его
    for part in catalog:
        catalog.remove(part.id)

    assert len(catalog) == 0
