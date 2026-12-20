import hashlib
import os

import pymysql
from pymysql.cursors import DictCursor

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "technodom_db",
    "charset": "utf8mb4",
    "cursorclass": DictCursor,
    "autocommit": False,
}


class PermissionErrorApp(Exception):
    pass


class ValidationErrorApp(Exception):
    pass


def get_connection():
    return pymysql.connect(**DB_CONFIG)


def hash_password(password: str, salt: str | None = None) -> str:
    if salt is None:
        salt = os.urandom(8).hex()
    digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return f"{salt}:{digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    if not stored_hash or ":" not in stored_hash:
        return False
    salt, expected = stored_hash.split(":", 1)
    actual = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return actual == expected


def check_role(user: dict, allowed_roles: list[str]):
    if not user or user.get("role") not in allowed_roles:
        raise PermissionErrorApp("Недостаточно прав для выполнения действия")


def authenticate(login: str, password: str) -> dict | None:
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE login = %s", (login,))
            user = cur.fetchone()
            if (
                user
                and user["role"] != "Гость"
                and verify_password(password, user["password_hash"])
            ):
                return user
            return None
    finally:
        conn.close()


def get_guest_user() -> dict:
    return {"id": 5, "full_name": "Гость", "login": "guest", "role": "Гость"}


# --- СПРАВОЧНИКИ ---
def get_dictionaries() -> dict:
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM categories ORDER BY name")
            cats = cur.fetchall()
            cur.execute("SELECT * FROM manufacturers ORDER BY name")
            mans = cur.fetchall()
            cur.execute("SELECT * FROM suppliers ORDER BY name")
            sups = cur.fetchall()
            cur.execute("SELECT * FROM pickup_points ORDER BY address")
            pickups = cur.fetchall()
            cur.execute(
                "SELECT id, full_name, login FROM users WHERE role = 'Клиент' ORDER BY full_name"
            )
            clients = cur.fetchall()
            return {
                "categories": cats,
                "manufacturers": mans,
                "suppliers": sups,
                "pickup_points": pickups,
                "clients": clients,
            }
    finally:
        conn.close()


# --- ТОВАРЫ ---
def get_products(
    search: str = "",
    category_id: int | None = None,
    manufacturer_id: int | None = None,
    sort_by: str = "name_asc",
) -> list[dict]:
    conn = get_connection()
    try:
        sql = """
            SELECT p.*, c.name AS category_name, m.name AS manufacturer_name, s.name AS supplier_name
            FROM products p
            JOIN categories c ON p.category_id = c.id
            JOIN manufacturers m ON p.manufacturer_id = m.id
            JOIN suppliers s ON p.supplier_id = s.id
            WHERE 1=1
        """
        params = []
        if search.strip():
            sql += " AND (p.article LIKE %s OR p.name LIKE %s)"
            like = f"%{search.strip()}%"
            params.extend([like, like])
        if category_id:
            sql += " AND p.category_id = %s"
            params.append(category_id)
        if manufacturer_id:
            sql += " AND p.manufacturer_id = %s"
            params.append(manufacturer_id)

        sort_map = {
            "name_asc": "p.name ASC",
            "name_desc": "p.name DESC",
            "price_asc": "p.price ASC",
            "price_desc": "p.price DESC",
            "stock_asc": "p.stock ASC",
            "stock_desc": "p.stock DESC",
        }
        sql += f" ORDER BY {sort_map.get(sort_by, 'p.name ASC')}"

        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        conn.close()


def validate_product_data(data: dict):
    if not data.get("article", "").strip():
        raise ValidationErrorApp("Артикул обязателен для заполнения.")
    if not data.get("name", "").strip():
        raise ValidationErrorApp("Наименование обязательно для заполнения.")
    if (
        not data.get("category_id")
        or not data.get("manufacturer_id")
        or not data.get("supplier_id")
    ):
        raise ValidationErrorApp("Категория, производитель и поставщик обязательны.")
    try:
        price = float(data["price"])
        stock = int(data["stock"])
        discount = int(data["discount"])
    except (ValueError, TypeError):
        raise ValidationErrorApp(
            "Цена, остаток и скидка должны быть корректными числами."
        )
    if price <= 0:
        raise ValidationErrorApp("Цена должна быть строго больше нуля.")
    if stock < 0:
        raise ValidationErrorApp("Количество на складе не может быть отрицательным.")
    if discount < 0 or discount > 90:
        raise ValidationErrorApp("Скидка должна быть в диапазоне от 0 до 90%.")


def save_product(user: dict, data: dict, product_id: int | None = None):
    check_role(user, ["Менеджер", "Администратор"])
    validate_product_data(data)
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            if product_id is None:
                cur.execute(
                    "SELECT id FROM products WHERE article = %s",
                    (data["article"].strip(),),
                )
                if cur.fetchone():
                    raise ValidationErrorApp("Товар с таким артикулом уже существует.")
                cur.execute(
                    """
                    INSERT INTO products (article, name, description, category_id, manufacturer_id, supplier_id, price, unit, stock, discount, image_path)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        data["article"].strip(),
                        data["name"].strip(),
                        data.get("description", "").strip(),
                        data["category_id"],
                        data["manufacturer_id"],
                        data["supplier_id"],
                        float(data["price"]),
                        data.get("unit", "шт.").strip() or "шт.",
                        int(data["stock"]),
                        int(data["discount"]),
                        data.get("image_path") or "picture.png",
                    ),
                )
            else:
                cur.execute(
                    "SELECT id FROM products WHERE article = %s AND id != %s",
                    (data["article"].strip(), product_id),
                )
                if cur.fetchone():
                    raise ValidationErrorApp("Товар с таким артикулом уже существует.")
                cur.execute(
                    """
                    UPDATE products
                    SET article=%s, name=%s, description=%s, category_id=%s, manufacturer_id=%s, supplier_id=%s, price=%s, unit=%s, stock=%s, discount=%s, image_path=%s
                    WHERE id=%s
                    """,
                    (
                        data["article"].strip(),
                        data["name"].strip(),
                        data.get("description", "").strip(),
                        data["category_id"],
                        data["manufacturer_id"],
                        data["supplier_id"],
                        float(data["price"]),
                        data.get("unit", "шт.").strip() or "шт.",
                        int(data["stock"]),
                        int(data["discount"]),
                        data.get("image_path") or "picture.png",
                        product_id,
                    ),
                )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_product(user: dict, product_id: int):
    check_role(user, ["Администратор"])
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) AS cnt FROM order_items WHERE product_id = %s",
                (product_id,),
            )
            if cur.fetchone()["cnt"] > 0:
                raise ValidationErrorApp(
                    "Нельзя удалить товар: он присутствует в заказах"
                )
            cur.execute("DELETE FROM products WHERE id = %s", (product_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# --- МОДИФИКАЦИЯ ВАРИАНТ 1: РАСЧЁТ ПЕРСОНАЛЬНОЙ СКИДКИ ---
def get_previous_orders_sum(user_id: int, exclude_order_id: int | None = None) -> float:
    conn = get_connection()
    try:
        sql = """
            SELECT COALESCE(SUM(oi.quantity * oi.price_at_order * (1 - p.discount / 100.0)), 0) AS prev_sum
            FROM orders o
            JOIN order_items oi ON o.id = oi.order_id
            JOIN products p ON oi.product_id = p.id
            WHERE o.user_id = %s AND o.status != 'Отменён'
        """
        params = [user_id]
        if exclude_order_id is not None:
            sql += " AND o.id != %s"
            params.append(exclude_order_id)
        with conn.cursor() as cur:
            cur.execute(sql, params)
            res = cur.fetchone()
            return round(float(res["prev_sum"]), 2)
    finally:
        conn.close()


def calculate_personal_discount(
    prev_sum: float, items_total: float
) -> tuple[int, float, float]:
    if prev_sum < 5000.0:
        percent = 0
    elif prev_sum < 15000.0:
        percent = 5
    else:
        percent = 10
    discount_amount = round(items_total * (percent / 100.0), 2)
    final_total = round(items_total - discount_amount, 2)
    return percent, discount_amount, final_total


# --- ЗАКАЗЫ ---
def get_orders(user: dict) -> list[dict]:
    check_role(user, ["Клиент", "Менеджер", "Администратор"])
    conn = get_connection()
    try:
        sql = """
            SELECT o.*, u.full_name AS client_name, pp.address AS pickup_address
            FROM orders o
            JOIN users u ON o.user_id = u.id
            JOIN pickup_points pp ON o.pickup_id = pp.id
        """
        params = []
        if user["role"] == "Клиент":
            sql += " WHERE o.user_id = %s"
            params.append(user["id"])
        sql += " ORDER BY o.order_date DESC, o.id DESC"

        with conn.cursor() as cur:
            cur.execute(sql, params)
            orders = cur.fetchall()
            for ord_row in orders:
                cur.execute(
                    """
                    SELECT oi.*, p.article, p.name AS product_name, p.discount AS product_discount
                    FROM order_items oi
                    JOIN products p ON oi.product_id = p.id
                    WHERE oi.order_id = %s
                    """,
                    (ord_row["id"],),
                )
                ord_row["items"] = cur.fetchall()
            return orders
    finally:
        conn.close()


def save_order(
    user: dict, order_data: dict, items: list[dict], order_id: int | None = None
):
    check_role(user, ["Администратор"])
    if not order_data.get("order_number", "").strip():
        raise ValidationErrorApp("Номер заказа обязателен.")
    if (
        not order_data.get("user_id")
        or not order_data.get("pickup_id")
        or not order_data.get("status")
    ):
        raise ValidationErrorApp("Клиент, пункт выдачи и статус обязательны.")
    if order_data["delivery_date"] < order_data["order_date"]:
        raise ValidationErrorApp("Дата выдачи не может быть раньше даты заказа.")
    if not items:
        raise ValidationErrorApp("Добавьте хотя бы одну позицию в заказ.")

    items_sum = 0.0
    for it in items:
        if int(it["quantity"]) <= 0:
            raise ValidationErrorApp(
                "Количество товара в позиции должно быть больше нуля."
            )
        line_sum = (
            int(it["quantity"])
            * float(it["price_at_order"])
            * (1 - int(it["discount"]) / 100.0)
        )
        items_sum += line_sum
    items_sum = round(items_sum, 2)

    prev_sum = get_previous_orders_sum(
        int(order_data["user_id"]), exclude_order_id=order_id
    )
    p_percent, p_amount, total_amt = calculate_personal_discount(prev_sum, items_sum)

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            if order_id is None:
                cur.execute(
                    "SELECT id FROM orders WHERE order_number = %s",
                    (order_data["order_number"].strip(),),
                )
                if cur.fetchone():
                    raise ValidationErrorApp("Заказ с таким номером уже существует.")
                cur.execute(
                    """
                    INSERT INTO orders (order_number, user_id, pickup_id, order_date, delivery_date, status, personal_discount_percent, personal_discount_amount, total_amount)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        order_data["order_number"].strip(),
                        order_data["user_id"],
                        order_data["pickup_id"],
                        order_data["order_date"],
                        order_data["delivery_date"],
                        order_data["status"],
                        p_percent,
                        p_amount,
                        total_amt,
                    ),
                )
                new_order_id = cur.lastrowid
            else:
                cur.execute(
                    "SELECT id FROM orders WHERE order_number = %s AND id != %s",
                    (order_data["order_number"].strip(), order_id),
                )
                if cur.fetchone():
                    raise ValidationErrorApp("Заказ с таким номером уже существует.")
                cur.execute(
                    """
                    UPDATE orders
                    SET order_number=%s, user_id=%s, pickup_id=%s, order_date=%s, delivery_date=%s, status=%s, personal_discount_percent=%s, personal_discount_amount=%s, total_amount=%s
                    WHERE id=%s
                    """,
                    (
                        order_data["order_number"].strip(),
                        order_data["user_id"],
                        order_data["pickup_id"],
                        order_data["order_date"],
                        order_data["delivery_date"],
                        order_data["status"],
                        p_percent,
                        p_amount,
                        total_amt,
                        order_id,
                    ),
                )
                new_order_id = order_id

            cur.execute("DELETE FROM order_items WHERE order_id = %s", (new_order_id,))
            for it in items:
                cur.execute(
                    """
                    INSERT INTO order_items (order_id, product_id, quantity, price_at_order)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        new_order_id,
                        it["product_id"],
                        int(it["quantity"]),
                        float(it["price_at_order"]),
                    ),
                )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_order(user: dict, order_id: int):
    check_role(user, ["Администратор"])
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM order_items WHERE order_id = %s", (order_id,))
            cur.execute("DELETE FROM orders WHERE id = %s", (order_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
