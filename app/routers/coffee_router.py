from typing import Annotated, Literal

from fastapi import APIRouter, Cookie, Depends, Form, Header, HTTPException, Query, Response, UploadFile
from PIL import Image
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.coffee_schema import Coffee, CoffeePatch, CoffeeResponse
from app.services import coffee_service

router = APIRouter(prefix="/coffees")


@router.get("", response_model=list[CoffeeResponse])
def get_all_coffees(
    db: Session = Depends(get_db),
    available: bool | None = None,
    limit: Annotated[int | None, Query(ge=1, le=100)] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return coffee_service.get_all_coffees(db, available, limit, offset)


@router.post("/import", status_code=201)
def import_coffees(
    menu: UploadFile,
    price: Annotated[float, Form(ge=0, allow_inf_nan=False)],
    available: Annotated[bool, Form()],
    db: Session = Depends(get_db),
) -> dict[str, int]:
    """Upload a UTF-8 text menu with one coffee name per line, all at the same price."""
    max_bytes = 64 * 1024
    content = menu.file.read(max_bytes + 1)
    if len(content) > max_bytes:
        raise HTTPException(413, "Menu exceeds 64 KiB")
    try:
        lines = content.decode("utf-8-sig").splitlines()
    except UnicodeDecodeError:
        raise HTTPException(422, "Menu must be UTF-8 text") from None
    names = [line.strip() for line in lines if line.strip()]
    if not names or any("\x00" in name for name in names):
        raise HTTPException(422, "Supply coffee names as plain text, one per line")
    return {"created": coffee_service.import_coffees(db, names, price, available)}


CupSize = Literal["small", "medium", "large"]


@router.get("/preferences")
def get_preferences(
    response: Response,
    x_cup_size: Annotated[CupSize | None, Header()] = None,
    cup_size: Annotated[CupSize | None, Cookie()] = None,
) -> dict[str, CupSize]:
    """Send X-Cup-Size to remember a size, or omit it to read the saved preference."""
    size = x_cup_size or cup_size or "medium"
    if x_cup_size is not None:
        response.set_cookie("cup_size", size, httponly=True, samesite="lax")
    response.headers["X-Cup-Size"] = size
    response.headers["Cache-Control"] = "no-store"
    return {"cup_size": size}


@router.post("", response_model=CoffeeResponse, status_code=201)
def create_coffee(data: Coffee, db: Session = Depends(get_db)):
    return coffee_service.create_coffee(db, data)


@router.put("/{coffee_id}", response_model=CoffeeResponse)
def replace_coffee(coffee_id: int, data: Coffee, db: Session = Depends(get_db)):
    coffee = coffee_service.replace_coffee(db, coffee_id, data)
    if coffee is None:
        raise HTTPException(status_code=404, detail="Coffee not found")
    return coffee


@router.patch("/{coffee_id}", response_model=CoffeeResponse)
def patch_coffee(coffee_id: int, data: CoffeePatch, db: Session = Depends(get_db)):
    coffee = coffee_service.patch_coffee(db, coffee_id, data)
    if coffee is None:
        raise HTTPException(status_code=404, detail="Coffee not found")
    return coffee


@router.delete("/{coffee_id}", status_code=204)
def delete_coffee(coffee_id: int, db: Session = Depends(get_db)):
    if not coffee_service.delete_coffee(db, coffee_id):
        raise HTTPException(status_code=404, detail="Coffee not found")


@router.put("/{coffee_id}/image", status_code=204)
def upload_image(coffee_id: int, image: UploadFile, db: Session = Depends(get_db)):
    """Upload or replace a JPEG or PNG photo of at least 64 KiB."""
    if image.size is not None and image.size < 64 * 1024:
        raise HTTPException(422, "Image must be at least 64 KiB")
    try:
        with Image.open(image.file, formats=("JPEG", "PNG")) as photo:
            content_type = Image.MIME[photo.format]
            photo.load()
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        raise HTTPException(415, "Upload a valid JPEG or PNG image") from None
    image.file.seek(0)
    if not coffee_service.save_image(db, coffee_id, content_type, image.file.read()):
        raise HTTPException(404, "Coffee not found")


@router.get("/{coffee_id}/image", response_class=Response, responses={
    200: {"content": {"image/jpeg": {}, "image/png": {}}}
})
def download_image(coffee_id: int, db: Session = Depends(get_db)):
    photo = coffee_service.get_image(db, coffee_id)
    if photo is None:
        raise HTTPException(404, "Coffee image not found")
    return Response(content=photo.image_data, media_type=photo.content_type)
