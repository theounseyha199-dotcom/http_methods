from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.coffee import CoffeeRow
from app.schemas.coffee_schema import Coffee, CoffeePatch


def get_all_coffees(db: Session) -> list[CoffeeRow]:
    stmt = select(CoffeeRow)
    return list(db.scalars(stmt).all())


def create_coffee(db: Session, data: Coffee) -> CoffeeRow:
    coffee = CoffeeRow(**data.model_dump())
    db.add(coffee)
    db.commit()
    db.refresh(coffee)
    return coffee


def replace_coffee(db: Session, coffee_id: int, data: Coffee) -> CoffeeRow | None:
    coffee = db.get(CoffeeRow, coffee_id, with_for_update=True)
    if coffee is None:
        return None

    coffee.name = data.name
    coffee.price = data.price
    coffee.available = data.available
    db.commit()
    db.refresh(coffee)
    return coffee


def patch_coffee(db: Session, coffee_id: int, data: CoffeePatch) -> CoffeeRow | None:
    coffee = db.get(CoffeeRow, coffee_id, with_for_update=True)
    if coffee is None:
        return None

    for field, value in data.items():
        setattr(coffee, field, value)
    db.commit()
    db.refresh(coffee)
    return coffee


def delete_coffee(db: Session, coffee_id: int) -> bool:
    coffee = db.get(CoffeeRow, coffee_id, with_for_update=True)
    if coffee is None:
        return False

    db.delete(coffee)
    db.commit()
    return True
