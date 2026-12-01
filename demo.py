from itertools import count
from typing import TypedDict

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()


# POST and PUT require the user's name.
class User(BaseModel):
    name: str


# PATCH accepts only the fields the client sends.
class UserPatch(TypedDict, total=False):
    name: str


# Keep the demo users in memory until the app restarts.
users = [
    {"id": 1, "name": "Dara"},
    {"id": 2, "name": "Sok"},
    {"id": 3, "name": "Vanna"},
]
user_ids = count(4)


def find_user(user_id: int) -> dict:
    # Find the user whose ID matches the URL.
    for user in users:
        if user["id"] == user_id:
            return user
    raise HTTPException(status_code=404, detail="User not found")


@app.get("/users")
async def get_users():
    return users


# Keep the original POST demo URL as well as the users route.
@app.post("/demopost", status_code=201)
@app.post("/users", status_code=201)
async def create_user(data: User) -> dict:
    user = {
        # Give each new user a unique ID.
        "id": next(user_ids),
        **data.model_dump(),
    }
    users.append(user)
    return user


@app.put("/users/{user_id}")
async def replace_user(user_id: int, data: User) -> dict:
    user = find_user(user_id)
    # Replace the user's details and keep the same ID.
    user.update(data.model_dump())
    return user


@app.patch("/users/{user_id}")
async def patch_user(user_id: int, data: UserPatch) -> dict:
    user = find_user(user_id)
    # Update only the fields in the request.
    user.update(data)
    return user


@app.delete("/users/{user_id}", status_code=204)
async def delete_user(user_id: int):
    users.remove(find_user(user_id))
