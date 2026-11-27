# Catalog-of-objects

Каталог авиационных деталей: предметная модель, каталог с поиском
и сохранение в JSON.

## Установка

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Пример использования

```python
from aviation.catalog import Catalog
from aviation.models import Part
from aviation.storage import load_catalog, save_catalog

catalog = Catalog()
catalog.add(Part("p1", "Топливный насос", "двигатель", 2015, "ОДК", 20000))
catalog.add(Part("p2", "Стойка шасси", "шасси", 2018, "Гидромаш", 30000))

catalog.get("p1")                     # деталь по id
catalog.find_by_category("двигатель") # список деталей категории
catalog.find_by_name("НАСОС")         # поиск по части названия без учёта регистра
len(catalog)                          # 2
"p1" in catalog                       # True

save_catalog(catalog, "catalog.json")
load_catalog(catalog, "catalog.json")
```

## Деталь (`Part`)

| Поле | Тип | Правило |
|---|---|---|
| `id` | str | непустая строка, уникальна в каталоге |
| `name` | str | непустая строка |
| `category` | str | непустая строка |
| `year` | int | год выпуска, от 1 до текущего года |
| `manufacturer` | str | производитель, непустая строка |
| `resource_hours` | int | ресурс в лётных часах, больше 0 |

Все правила проверяются при создании детали. Деталь неизменяемая
(`frozen=True`), поэтому после проверки стать неправильной не может.

## Порядок итерации

`for part in catalog` перебирает детали **в порядке добавления**.
Деталь, удалённая и добавленная снова, оказывается в конце.

## Формат файла

```json
{
  "format_version": 1,
  "items": [
    {"id": "p1", "name": "Топливный насос", "category": "двигатель",
     "year": 2015, "manufacturer": "ОДК", "resource_hours": 20000}
  ]
}
```

Если файл повреждён или его версия не поддерживается, загрузка
завершается ошибкой, а каталог остаётся таким, каким был до загрузки.

## Проверка

```bash
python -m pytest
ruff check .
```
