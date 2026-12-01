from itertools import count
from typing import TypedDict

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Create the FastAPI app that handles HTTP requests.
app = FastAPI()

# Define the name and price required in a coffee request.
class Coffee(BaseModel):
    name: str
    price: float

# PATCH accepts either field on its own.
class CoffeePatch(TypedDict, total=False):
    name: str
    price: float


# Store coffees in memory until the app restarts.
coffees = []
coffee_ids = count(1)


# Respond with 201 Created when a coffee is added.
@app.post("/demopost", status_code=201)
async def create_coffee(data: Coffee) -> dict:
    coffee = {
        # Assign an ID starting at 1.
        "id": next(coffee_ids),
        # Copy the validated name and price into the dictionary.
        **data.model_dump(),
    }
    # Save the coffee in memory.
    coffees.append(coffee)
    # Return the saved coffee and its ID as JSON.
    return coffee

def find_coffee(coffee_id: int) -> dict:
    # Find the coffee whose ID matches the URL.
    for coffee in coffees:
        if coffee["id"] == coffee_id:
            return coffee
    raise HTTPException(status_code=404, detail="Coffee not found")


@app.put("/coffees/{coffee_id}")
async def update_coffee(coffee_id: int, data: Coffee) -> dict:
    coffee = find_coffee(coffee_id)
    # Replace both fields with values from the request body.
    coffee.update(data.model_dump())
    return coffee


@app.patch("/coffees/{coffee_id}")
async def patch_coffee(coffee_id: int, data: CoffeePatch) -> dict:
    coffee = find_coffee(coffee_id)
    # Update only the fields sent in the request.
    coffee.update(data)
    return coffee


@app.delete("/coffees/{coffee_id}", status_code=204)
async def delete_coffee(coffee_id: int):
    # Remove the matching coffee from the list.
    coffees.remove(find_coffee(coffee_id))
