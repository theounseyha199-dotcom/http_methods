from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database.database import Base


class CoffeeRow(Base):
    __tablename__ = "coffees"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    price: Mapped[float]
    available: Mapped[bool]


class CoffeeImage(Base):
    __tablename__ = "coffee_images"

    coffee_id: Mapped[int] = mapped_column(ForeignKey("coffees.id", ondelete="CASCADE"), primary_key=True)
    content_type: Mapped[str]
    image_data: Mapped[bytes]
