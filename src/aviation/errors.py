"""Исключения предметной области для каталога авиационных деталей."""


class CatalogError(Exception):
    """Базовое исключение для всех ошибок каталога."""


class Invalid_Item_Error(CatalogError):
    """Ошибка валидации или некорректного типа сущности."""


class Duplicate_Id_Error(CatalogError):
    """Ошибка при попытке добавить объект с уже существующим ID."""


class Item_Not_Found_Error(CatalogError):
    """Ошибка при обращении к отсутствующему в каталоге объекту."""


class Unsupported_Version_Error(CatalogError):
    """Ошибка при загрузке файла с неподдерживаемой версией формата."""


class Corrupted_File_Error(CatalogError):
    """Ошибка структуры, синтаксиса или целостности файла каталога."""
