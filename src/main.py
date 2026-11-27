"""Демонстрация базовых возможностей пакета aviation."""

from pathlib import Path

from aviation.catalog import Catalog
from aviation.models import Part
from aviation.storage import load_catalog, save_catalog


def main() -> None:
    """Создаёт детали, выполняет операции с каталогом и проверяет работу с JSON."""
    p1 = Part(
        id="ENG-01",
        name="Турбореактивный двигатель ПД-14",
        category="Двигатели",
        year=2023,
        manufacturer="ОДК-Пермские моторы",
        resource_hours=15000,
    )
    p2 = Part(
        id="HYD-02",
        name="Топливный насос высокого давления",
        category="Топливная система",
        year=2022,
        manufacturer="Агрегат",
        resource_hours=8000,
    )
    p3 = Part(
        id="HYD-03",
        name="Насос подкачки топлива",
        category="Топливная система",
        year=2024,
        manufacturer="Гидроавтоматика",
        resource_hours=10000,
    )

    catalog = Catalog()
    catalog.add(p1)
    catalog.add(p2)
    catalog.add(p3)

    print("Количество:", len(catalog))
    print("Есть ENG-01:", "ENG-01" in catalog)
    print("Получение по ID:", catalog.get("ENG-01"))

    print("\nВсе детали:")
    for item in catalog:
        print(" -", item)

    print("\nПо категории 'Топливная система':")
    print(catalog.find_by_category("Топливная система"))

    print("\nПо имени 'насос':")
    print(catalog.find_by_name("насос"))

    catalog.remove("HYD-03")
    print("\nПосле удаления HYD-03, количество:", len(catalog))

    file_path = Path("catalog.json")
    save_catalog(catalog, file_path)

    loaded_catalog = Catalog()
    load_catalog(loaded_catalog, file_path)
    print("Загружено из JSON:", len(loaded_catalog))

    file_path.unlink()


if __name__ == "__main__":
    main()