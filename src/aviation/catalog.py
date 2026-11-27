"""Реализация каталога авиационных деталей."""

from aviation.errors import Duplicate_Id_Error, Invalid_Item_Error, Item_Not_Found_Error
from aviation.models import Part


class Catalog:
    """Каталог авиационных деталей.

    Порядок итерации детерминирован и соответствует порядку добавления элементов.
    """

    def __init__(self) -> None:
        """Инициализирует пустой каталог."""
        self._items: dict[str, Part] = {}

    def add(self, item: Part) -> None:
        """Добавляет деталь в каталог, запрещая дубликаты ID."""
        if not isinstance(item, Part):
            raise Invalid_Item_Error(f"в каталог можно добавить только Part, а не {item!r}")
        if item.id in self._items:
            raise Duplicate_Id_Error(f"деталь с id {item.id!r} уже есть в каталоге")
        self._items[item.id] = item

    def get(self, item_id: str) -> Part:
        """Возвращает деталь по её идентификатору."""
        if item_id not in self._items:
            raise Item_Not_Found_Error(f"детали с id {item_id!r} нет в каталоге")
        return self._items[item_id]

    def remove(self, item_id: str) -> None:
        """Удаляет деталь из каталога по её идентификатору."""
        if item_id not in self._items:
            raise Item_Not_Found_Error(f"детали с id {item_id!r} нет в каталоге")
        del self._items[item_id]

    def clear(self) -> None:
        """Удаляет все детали из каталога."""
        self._items.clear()

    def find_by_category(self, category: str) -> list[Part]:
        """Возвращает новый список деталей указанной категории."""
        return [item for item in self._items.values() if item.category == category]

    def find_by_name(self, query: str) -> list[Part]:
        """Ищет детали по подстроке в названии без учёта регистра."""
        query = query.lower()
        return [item for item in self._items.values() if query in item.name.lower()]

    def __len__(self) -> int:
        """Возвращает количество деталей в каталоге."""
        return len(self._items)

    def __iter__(self):
        """Возвращает итератор по деталям в порядке их добавления."""
        return iter(list(self._items.values()))

    def __contains__(self, item_id: str) -> bool:
        """Проверяет наличие детали с указанным ID в каталоге."""
        return item_id in self._items