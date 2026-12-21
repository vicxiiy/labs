class CourseError(Exception):
    """Базовая ошибка приложения."""

class ValidationError(CourseError):
    pass

class NotFoundError(CourseError):
    pass

class StorageError(CourseError):
    pass

except CourseError as error:
    print("Ошибка:", error)
