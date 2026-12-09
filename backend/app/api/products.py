
import sqlite3

from fastapi import APIRouter, HTTPException

from app.database import get_connection
from app.schemas import ProductCreate, TagCreate

router = APIRouter(prefix="/products", tags=["Products"])


@router.post("/")
def add_product(product: ProductCreate):
    conn = get_connection()

    cursor = conn.execute(
        """
        INSERT INTO products
        (name, brand, price, expected_weight_g, tolerance_g)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            product.name,
            product.brand,
            product.price,
            product.expected_weight_g,
            product.tolerance_g
        )
    )

    product_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return {
        "message": "Product registered successfully",
        "product_id": product_id
    }


@router.get("/")
def get_products():
    conn = get_connection()

    rows = conn.execute(
        "SELECT * FROM products"
    ).fetchall()

    conn.close()

    return [dict(row) for row in rows]


@router.post("/{product_id}/tags")
def register_tag(product_id: int, tag: TagCreate):
    conn = get_connection()

    product = conn.execute(
        "SELECT id FROM products WHERE id = ?",
        (product_id,)
    ).fetchone()

    if product is None:
        conn.close()
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    try:
        conn.execute(
            "INSERT INTO nfc_tags (uid, product_id) VALUES (?, ?)",
            (tag.uid.strip(), product_id)
        )

        conn.commit()

    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(
            status_code=409,
            detail="This NFC UID is already registered"
        )

    conn.close()

    return {
        "message": "NFC tag registered successfully",
        "uid": tag.uid,
        "product_id": product_id
    }
