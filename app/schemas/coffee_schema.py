from typing import TypedDict

from pydantic import BaseModel


class Coffee(BaseModel):
    name: str
    price: float
    available: bool


class CoffeeResponse(Coffee):
    id: int


class CoffeePatch(TypedDict, total=False):
    name: str
    price: float
    available: bool
