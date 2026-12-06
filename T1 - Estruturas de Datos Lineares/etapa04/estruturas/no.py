from dataclasses import dataclass
from typing import Generic, TypeVar
T = TypeVar('T')

@dataclass
class NoSimples(Generic[T]):
    dado: T
    proximo: 'NoSimples[T] | None' = None
