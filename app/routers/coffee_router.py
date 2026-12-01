from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.coffee_schema import Coffee, CoffeeResponse
from app.services import coffee_service

router = APIRouter(prefix="/coffees")


@router.get("", response_model=list[CoffeeResponse])
def get_all_coffees(db: Session = Depends(get_db)):
    return coffee_service.get_all_coffees(db)


@router.post("", response_model=CoffeeResponse, status_code=201)
def create_coffee(data: Coffee, db: Session = Depends(get_db)):
    return coffee_service.create_coffee(db, data)


@router.put("/{coffee_id}", response_model=CoffeeResponse)
def replace_coffee(coffee_id: int, data: Coffee, db: Session = Depends(get_db)):
    coffee = coffee_service.replace_coffee(db, coffee_id, data)
    if coffee is None:
        raise HTTPException(status_code=404, detail="Coffee not found")
    return coffee
