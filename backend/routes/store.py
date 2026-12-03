
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import BotProduct

router = APIRouter(prefix="/store", tags=["BOT STORE"])


def product_response(product):
    return {
        "id": product.id,
        "name": product.name,
        "slug": product.slug,
        "description": product.description,
        "price": float(product.price),
        "billing_period": product.billing_period,
        "features": product.features or [],
        "image_url": product.image_url,
        "active": product.active
    }


@router.get("/products")
def list_products(db: Session = Depends(get_db)):
    products = (
        db.query(BotProduct)
        .filter(BotProduct.active == True)
        .order_by(BotProduct.id.asc())
        .all()
    )

    return [product_response(product) for product in products]


@router.get("/products/{slug}")
def product_details(slug: str, db: Session = Depends(get_db)):
    product = (
        db.query(BotProduct)
        .filter(
            BotProduct.slug == slug,
            BotProduct.active == True
        )
        .first()
    )

    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    return product_response(product)
