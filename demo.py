from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class Coffee(BaseModel):
    name: str
    price: float

coffees = []


@app.post("/demopost", status_code=201)
def create_coffee(data: Coffee) -> dict:

    coffee = {
        "id": len(coffees) + 1,
        **data.model_dump()
    }
    coffees.append(coffee)
    return coffee

@app.put("/coffees/{coffee_id}")
def update_coffee(coffee_id: int, data: Coffee) -> dict:

    for coffee in coffees:

        if coffee["id"] == coffee_id:

            coffee["name"] = data.name
            coffee["price"] = data.price

            return coffee

    raise HTTPException(
        status_code=404,
        detail="Coffee not found"
    )
