from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.coffee import CoffeeImage, CoffeeRow
from app.schemas.coffee_schema import Coffee, CoffeePatch


def get_all_coffees(
    db: Session, available: bool | None = None, limit: int | None = None, offset: int = 0
) -> list[CoffeeRow]:
    stmt = select(CoffeeRow).order_by(CoffeeRow.id)
    if available is not None:
        stmt = stmt.where(CoffeeRow.available == available)
    stmt = stmt.offset(offset).limit(limit)
    return list(db.scalars(stmt).all())


def import_coffees(db: Session, names: list[str], price: float, available: bool) -> int:
    rows = [CoffeeRow(name=name, price=price, available=available) for name in names]
    db.add_all(rows)
    db.commit()
    return len(rows)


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


def save_image(db: Session, coffee_id: int, content_type: str, content: bytes) -> bool:
    if db.get(CoffeeRow, coffee_id, with_for_update=True) is None:
        return False
    db.merge(CoffeeImage(coffee_id=coffee_id, content_type=content_type, image_data=content))
    db.commit()
    return True


def get_image(db: Session, coffee_id: int) -> CoffeeImage | None:
    return db.get(CoffeeImage, coffee_id)
