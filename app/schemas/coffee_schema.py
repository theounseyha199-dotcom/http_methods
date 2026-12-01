from pydantic import BaseModel


class Coffee(BaseModel):
    name: str
    price: float
    available: bool


class CoffeeResponse(Coffee):
    id: int
