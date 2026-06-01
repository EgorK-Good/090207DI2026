import os
import sqlite3
from typing import Any

import config

DB_PATH = config.DB_PATH
SQL_SCRIPT = config.SQL_SCRIPT


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def _get_schema_version(connection):
    try:
        cursor = connection.execute("SELECT version FROM schema_version LIMIT 1")
        row = cursor.fetchone()
        if row is None:
            return 0
        return row[0]
    except sqlite3.Error:
        return 0


def init_database():
    os.makedirs(config.PRODUCTS_IMAGES_DIR, exist_ok=True)
    if not os.path.exists(DB_PATH):
        _create_database()
        return
    connection = get_connection()
    try:
        version = _get_schema_version(connection)
    finally:
        connection.close()
    if version != config.SCHEMA_VERSION:
        os.remove(DB_PATH)
        _create_database()


def _create_database():
    with open(SQL_SCRIPT, encoding="utf-8") as file:
        script = file.read()
    connection = get_connection()
    try:
        connection.executescript(script)
        connection.commit()
    finally:
        connection.close()


def check_user(login, password):
    connection = get_connection()
    try:
        cursor = connection.execute(
            "SELECT id, full_name, role FROM users WHERE login = ? AND password = ?",
            (login.strip(), password),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return row["id"], row["full_name"], row["role"]
    finally:
        connection.close()


def get_categories():
    connection = get_connection()
    try:
        cursor = connection.execute("SELECT id, name FROM categories ORDER BY name")
        return [tuple(row) for row in cursor.fetchall()]
    finally:
        connection.close()


def get_suppliers():
    connection = get_connection()
    try:
        cursor = connection.execute("SELECT id, name FROM suppliers ORDER BY name")
        return [tuple(row) for row in cursor.fetchall()]
    finally:
        connection.close()


def get_order_statuses():
    connection = get_connection()
    try:
        cursor = connection.execute("SELECT id, name FROM order_statuses ORDER BY id")
        return [tuple(row) for row in cursor.fetchall()]
    finally:
        connection.close()


def _product_select_query():
    return """
        SELECT
            p.id,
            p.name,
            p.description,
            p.manufacturer,
            p.price,
            p.unit,
            p.quantity,
            p.discount,
            p.image_path,
            c.name AS category_name,
            s.name AS supplier_name
        FROM products p
        JOIN categories c ON c.id = p.category_id
        JOIN suppliers s ON s.id = p.supplier_id
    """


def get_products(
    search_text="",
    discount_range=None,
    sort_field=None,
    sort_ascending=True,
):
    query = _product_select_query() + " WHERE 1=1"
    params: list[Any] = []

    if search_text.strip():
        pattern = f"%{search_text.strip()}%"
        query += """
            AND (
                p.name LIKE ?
                OR p.description LIKE ?
                OR p.manufacturer LIKE ?
                OR c.name LIKE ?
                OR s.name LIKE ?
                OR p.unit LIKE ?
                OR CAST(p.price AS TEXT) LIKE ?
                OR CAST(p.quantity AS TEXT) LIKE ?
                OR CAST(p.discount AS TEXT) LIKE ?
            )
        """
        params.extend([pattern] * 9)

    if discount_range is not None:
        min_discount, max_discount = discount_range
        query += " AND p.discount >= ? AND p.discount <= ?"
        params.extend([min_discount, max_discount])

    if sort_field == "price":
        direction = "ASC" if sort_ascending else "DESC"
        query += f" ORDER BY p.price {direction}, p.id"
    elif sort_field == "quantity":
        direction = "ASC" if sort_ascending else "DESC"
        query += f" ORDER BY p.quantity {direction}, p.id"
    else:
        query += " ORDER BY p.id"

    connection = get_connection()
    try:
        cursor = connection.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()


def get_product_by_id(product_id):
    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            SELECT
                p.id, p.name, p.category_id, p.description, p.manufacturer,
                p.supplier_id, p.price, p.unit, p.quantity, p.discount, p.image_path
            FROM products p
            WHERE p.id = ?
            """,
            (product_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return dict(row)
    finally:
        connection.close()


def get_next_product_id():
    connection = get_connection()
    try:
        cursor = connection.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM products")
        return cursor.fetchone()[0]
    finally:
        connection.close()


def insert_product(data):
    connection = get_connection()
    try:
        connection.execute(
            """
            INSERT INTO products (
                name, category_id, description, manufacturer, supplier_id,
                price, unit, quantity, discount, image_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["name"],
                data["category_id"],
                data["description"],
                data["manufacturer"],
                data["supplier_id"],
                data["price"],
                data["unit"],
                data["quantity"],
                data["discount"],
                data.get("image_path"),
            ),
        )
        connection.commit()
        return connection.execute("SELECT last_insert_rowid()").fetchone()[0]
    finally:
        connection.close()


def update_product(product_id, data):
    connection = get_connection()
    try:
        connection.execute(
            """
            UPDATE products SET
                name = ?, category_id = ?, description = ?, manufacturer = ?,
                supplier_id = ?, price = ?, unit = ?, quantity = ?,
                discount = ?, image_path = ?
            WHERE id = ?
            """,
            (
                data["name"],
                data["category_id"],
                data["description"],
                data["manufacturer"],
                data["supplier_id"],
                data["price"],
                data["unit"],
                data["quantity"],
                data["discount"],
                data.get("image_path"),
                product_id,
            ),
        )
        connection.commit()
    finally:
        connection.close()


def delete_product(product_id):
    connection = get_connection()
    try:
        cursor = connection.execute(
            "SELECT COUNT(*) FROM orders WHERE product_id = ?",
            (product_id,),
        )
        if cursor.fetchone()[0] > 0:
            return False, "Товар нельзя удалить: он присутствует в заказе."
        connection.execute("DELETE FROM products WHERE id = ?", (product_id,))
        connection.commit()
        return True, ""
    finally:
        connection.close()


def get_orders():
    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            SELECT
                o.id,
                o.article,
                o.pickup_address,
                o.order_date,
                o.delivery_date,
                os.name AS status_name,
                p.name AS product_name
            FROM orders o
            JOIN order_statuses os ON os.id = o.status_id
            LEFT JOIN products p ON p.id = o.product_id
            ORDER BY o.id
            """
        )
        return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()


def get_order_by_id(order_id):
    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            SELECT id, article, status_id, pickup_address,
                   order_date, delivery_date, product_id
            FROM orders
            WHERE id = ?
            """,
            (order_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return dict(row)
    finally:
        connection.close()


def get_next_order_id():
    connection = get_connection()
    try:
        cursor = connection.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM orders")
        return cursor.fetchone()[0]
    finally:
        connection.close()


def insert_order(data):
    connection = get_connection()
    try:
        connection.execute(
            """
            INSERT INTO orders (
                article, status_id, pickup_address,
                order_date, delivery_date, product_id
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                data["article"],
                data["status_id"],
                data["pickup_address"],
                data["order_date"],
                data["delivery_date"],
                data.get("product_id"),
            ),
        )
        connection.commit()
    finally:
        connection.close()


def update_order(order_id, data):
    connection = get_connection()
    try:
        connection.execute(
            """
            UPDATE orders SET
                article = ?, status_id = ?, pickup_address = ?,
                order_date = ?, delivery_date = ?, product_id = ?
            WHERE id = ?
            """,
            (
                data["article"],
                data["status_id"],
                data["pickup_address"],
                data["order_date"],
                data["delivery_date"],
                data.get("product_id"),
                order_id,
            ),
        )
        connection.commit()
    finally:
        connection.close()


def delete_order(order_id):
    connection = get_connection()
    try:
        connection.execute("DELETE FROM orders WHERE id = ?", (order_id,))
        connection.commit()
    finally:
        connection.close()


def get_products_for_order_combo():
    connection = get_connection()
    try:
        cursor = connection.execute(
            "SELECT id, name FROM products ORDER BY name"
        )
        return [tuple(row) for row in cursor.fetchall()]
    finally:
        connection.close()
