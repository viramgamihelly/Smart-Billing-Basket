
from fastapi import HTTPException

from app.database import get_connection


def process_scan(uid, weight_before_g, weight_after_g):

    conn = get_connection()

    tag = conn.execute(
        """
        SELECT
            nfc_tags.uid,
            products.id AS product_id,
            products.name,
            products.brand,
            products.price,
            products.expected_weight_g,
            products.tolerance_g
        FROM nfc_tags
        JOIN products
        ON nfc_tags.product_id = products.id
        WHERE nfc_tags.uid = ?
        """,
        (uid.strip(),)
    ).fetchone()

    if tag is None:
        conn.close()
        raise HTTPException(
            status_code=404,
            detail="Unregistered NFC tag"
        )

    existing_item = conn.execute(
        "SELECT uid FROM basket_items WHERE uid = ?",
        (uid.strip(),)
    ).fetchone()

    if existing_item is None:
        action = "ADD"
        expected_delta = tag["expected_weight_g"]
    else:
        action = "REMOVE"
        expected_delta = -tag["expected_weight_g"]

    actual_delta = weight_after_g - weight_before_g

    difference = abs(actual_delta - expected_delta)

    if difference > tag["tolerance_g"]:
        conn.close()

        return {
            "status": "MISMATCH",
            "action": action,
            "product": tag["name"],
            "expected_weight_change_g": expected_delta,
            "actual_weight_change_g": actual_delta,
            "difference_g": round(difference, 2),
            "message": "Weight verification failed. Basket unchanged."
        }

    if action == "ADD":
        conn.execute(
            """
            INSERT INTO basket_items (uid, product_id)
            VALUES (?, ?)
            """,
            (uid.strip(), tag["product_id"])
        )
    else:
        conn.execute(
            "DELETE FROM basket_items WHERE uid = ?",
            (uid.strip(),)
        )

    conn.commit()
    conn.close()

    return {
        "status": "SUCCESS",
        "action": action,
        "product": tag["name"],
        "price": tag["price"],
        "expected_weight_change_g": expected_delta,
        "actual_weight_change_g": actual_delta,
        "message": f"Product {action.lower()}ed successfully"
    }
