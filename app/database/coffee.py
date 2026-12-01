from sqlalchemy.orm import Mapped, mapped_column

from app.database.database import Base


class CoffeeRow(Base):
    __tablename__ = "coffees"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    price: Mapped[float]
    available: Mapped[bool]
