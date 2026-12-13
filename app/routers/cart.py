from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Cart, CartItem, Product, User
from app.schemas import CartItemIn, CartItemOut, CartOut

router = APIRouter(prefix="/cart", tags=["cart"])


async def get_cart(db: AsyncSession, user: User) -> Cart:
    cart = await db.scalar(
        select(Cart)
        .options(selectinload(Cart.items).selectinload(CartItem.product))
        .where(Cart.user_id == user.id)
        .execution_options(populate_existing=True)
    )
    if cart is None:
        cart = Cart(user_id=user.id)
        db.add(cart)
        await db.commit()
        await db.refresh(cart)
    return cart


def serialize(cart: Cart) -> CartOut:
    items = [
        CartItemOut(
            product_id=i.product_id,
            name=i.product.name,
            price=i.product.price,
            quantity=i.quantity,
            subtotal=i.product.price * i.quantity,
        )
        for i in cart.items
    ]
    return CartOut(items=items, total=sum(i.subtotal for i in items))


@router.get("", response_model=CartOut)
async def view_cart(
    db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
):
    cart = await get_cart(db, user)
    return serialize(cart)


@router.post("/items", response_model=CartOut)
async def add_items(
    data: list[CartItemIn],
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    cart = await get_cart(db, user)
    for entry in data:
        product = await db.get(Product, entry.product_id)
        if product is None or not product.is_active:
            raise HTTPException(status_code=404, detail="Товар не найден")
        item = await db.scalar(
            select(CartItem).where(
                CartItem.cart_id == cart.id,
                CartItem.product_id == entry.product_id,
            )
        )
        if item:
            item.quantity += entry.quantity
        else:
            db.add(
                CartItem(
                    cart_id=cart.id,
                    product_id=entry.product_id,
                    quantity=entry.quantity,
                )
            )
    await db.commit()
    return serialize(await get_cart(db, user))


@router.delete("/items/{product_id}", response_model=CartOut)
async def remove_item(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    cart = await get_cart(db, user)
    item = await db.scalar(
        select(CartItem).where(
            CartItem.cart_id == cart.id, CartItem.product_id == product_id
        )
    )
    if item:
        await db.delete(item)
        await db.commit()
    return serialize(await get_cart(db, user))


@router.delete("", response_model=CartOut)
async def clear_cart(
    db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
):
    cart = await get_cart(db, user)
    for item in list(cart.items):
        await db.delete(item)
    await db.commit()
    return serialize(await get_cart(db, user))


@router.get("/total")
async def cart_total(
    db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
):
    cart = await get_cart(db, user)
    return {"total": serialize(cart).total}
