from __future__ import annotations


class DomainError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class ValidationError(DomainError):
    pass


class EntityNotFoundError(DomainError):
    pass


class ConflictError(DomainError):
    pass
