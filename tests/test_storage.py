import json

import pytest

from aviation.catalog import Catalog
from aviation.errors import Corrupted_File_Error, Unsupported_Version_Error
from aviation.models import Part
from aviation.storage import load_catalog, save_catalog


def make_part(part_id="p1", name="Топливный насос", category="двигатель", year=2015,
              manufacturer="ОДК", resource_hours=20000):
    return Part(part_id, name, category, year, manufacturer, resource_hours)


# помощник: записать произвольный словарь в JSON-файл
def write_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False)


# правильная запись детали в виде словаря, как она лежит в файле
GOOD_ITEM = {
    "id": "new",
    "name": "Стойка шасси",
    "category": "шасси",
    "year": 2018,
    "manufacturer": "Гидромаш",
    "resource_hours": 30000,
}


# ---------- round trip ----------


def test_round_trip(tmp_path):
    path = tmp_path / "catalog.json"
    catalog = Catalog()
    catalog.add(make_part("p2", name="Стойка шасси", category="шасси"))
    catalog.add(make_part("p1"))

    save_catalog(catalog, path)
    loaded = Catalog()
    load_catalog(loaded, path)

    # те же детали в том же порядке
    assert list(loaded) == list(catalog)


def test_file_has_format_version(tmp_path):
    path = tmp_path / "catalog.json"
    catalog = Catalog()
    catalog.add(make_part())

    save_catalog(catalog, path)

    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    assert data["format_version"] == 1
    assert data["items"][0]["id"] == "p1"


def test_unicode_in_file(tmp_path):
    path = tmp_path / "catalog.json"
    catalog = Catalog()
    catalog.add(make_part(manufacturer="Авиадвигатель"))

    save_catalog(catalog, path)

    # в файле русские буквы, а не А...
    assert "Авиадвигатель" in path.read_text(encoding="utf-8")


def test_empty_catalog(tmp_path):
    path = tmp_path / "catalog.json"

    save_catalog(Catalog(), path)
    loaded = Catalog()
    load_catalog(loaded, path)

    assert len(loaded) == 0


# ---------- повреждённый файл и неизвестная версия ----------


def test_corrupted_json(tmp_path):
    path = tmp_path / "catalog.json"
    path.write_text("{это не json", encoding="utf-8")

    with pytest.raises(Corrupted_File_Error):
        load_catalog(Catalog(), path)


def test_unknown_version(tmp_path):
    path = tmp_path / "catalog.json"
    write_json(path, {"format_version": 2, "items": []})

    with pytest.raises(Unsupported_Version_Error):
        load_catalog(Catalog(), path)


def test_missing_version(tmp_path):
    path = tmp_path / "catalog.json"
    write_json(path, {"items": []})

    with pytest.raises(Corrupted_File_Error):
        load_catalog(Catalog(), path)


def test_invalid_item_in_file(tmp_path):
    path = tmp_path / "catalog.json"
    bad_item = {**GOOD_ITEM, "resource_hours": 0}  # копия GOOD_ITEM, но ресурс 0
    write_json(path, {"format_version": 1, "items": [bad_item]})

    with pytest.raises(Corrupted_File_Error, match="элемент 1"):
        load_catalog(Catalog(), path)


def test_missing_field_in_file(tmp_path):
    path = tmp_path / "catalog.json"
    write_json(path, {"format_version": 1, "items": [{"id": "p1", "name": "Без полей"}]})

    with pytest.raises(Corrupted_File_Error):
        load_catalog(Catalog(), path)


def test_duplicate_id_in_file(tmp_path):
    path = tmp_path / "catalog.json"
    write_json(path, {"format_version": 1, "items": [GOOD_ITEM, GOOD_ITEM]})

    with pytest.raises(Corrupted_File_Error, match="элемент 2"):
        load_catalog(Catalog(), path)


# ---------- нет частичного изменения после ошибки ----------


def test_no_partial_change_after_bad_item(tmp_path):
    path = tmp_path / "catalog.json"
    # первая деталь в файле правильная, вторая - нет
    bad_item = {**GOOD_ITEM, "id": "bad", "year": -1}
    write_json(path, {"format_version": 1, "items": [GOOD_ITEM, bad_item]})

    catalog = Catalog()
    catalog.add(make_part("old"))

    with pytest.raises(Corrupted_File_Error):
        load_catalog(catalog, path)

    # каталог такой же, как до загрузки: правильная первая деталь тоже не попала
    assert [part.id for part in catalog] == ["old"]


def test_no_change_after_corrupted_json(tmp_path):
    path = tmp_path / "catalog.json"
    path.write_text("{это не json", encoding="utf-8")

    catalog = Catalog()
    catalog.add(make_part("old"))

    with pytest.raises(Corrupted_File_Error):
        load_catalog(catalog, path)

    assert [part.id for part in catalog] == ["old"]


def test_no_change_after_unknown_version(tmp_path):
    path = tmp_path / "catalog.json"
    write_json(path, {"format_version": 99, "items": [GOOD_ITEM]})

    catalog = Catalog()
    catalog.add(make_part("old"))

    with pytest.raises(Unsupported_Version_Error):
        load_catalog(catalog, path)

    assert [part.id for part in catalog] == ["old"]
