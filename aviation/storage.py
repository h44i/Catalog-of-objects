"""Сохранение и загрузка каталога авиационных деталей в формате JSON."""

import json
from dataclasses import asdict

from aviation.catalog import Catalog
from aviation.errors import (
    Corrupted_File_Error,
    Duplicate_Id_Error,
    Invalid_Item_Error,
    Unsupported_Version_Error,
)
from aviation.models import Part

FORMAT_VERSION = 1


def save_catalog(catalog: Catalog, path) -> None:
    """Сохраняет содержимое каталога в JSON-файл."""
    data = {
        "format_version": FORMAT_VERSION,
        "items": [asdict(item) for item in catalog],
    }
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def load_catalog(catalog: Catalog, path) -> None:
    """Атомарно загружает данные из JSON-файла в существующий каталог."""
    new_catalog = read_catalog(path)

    catalog.clear()
    for item in new_catalog:
        catalog.add(item)


def read_catalog(path) -> Catalog:
    """Читает и валидирует JSON-файл, возвращая новый экземпляр каталога."""
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise Corrupted_File_Error(f"{path}: файл не является корректным JSON")

    if not isinstance(data, dict):
        raise Corrupted_File_Error(f"{path}: в корне документа должен быть JSON-объект")

    if "format_version" not in data:
        raise Corrupted_File_Error(f"{path}: нет поля format_version")

    version = data["format_version"]
    if version != FORMAT_VERSION:
        raise Unsupported_Version_Error(f"{path}: неподдерживаемая версия формата {version!r}")

    items = data.get("items")
    if not isinstance(items, list):
        raise Corrupted_File_Error(f"{path}: поле items должно быть списком")

    new_catalog = Catalog()
    for number, item_data in enumerate(items, start=1):
        if not isinstance(item_data, dict):
            raise Corrupted_File_Error(f"{path}: элемент {number} должен быть объектом")
        try:
            new_catalog.add(Part(**item_data))
        except (TypeError, Invalid_Item_Error, Duplicate_Id_Error) as e:
            raise Corrupted_File_Error(f"{path}: элемент {number}: {e}")

    return new_catalog