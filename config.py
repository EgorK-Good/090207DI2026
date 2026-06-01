import os

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "shop.db")
SQL_SCRIPT = os.path.join(APP_DIR, "init_db.sql")
IMAGES_DIR = os.path.join(APP_DIR, "images")
PRODUCTS_IMAGES_DIR = os.path.join(IMAGES_DIR, "products")
PLACEHOLDER_IMAGE = os.path.join(IMAGES_DIR, "picture.png")
LOGO_IMAGE = os.path.join(IMAGES_DIR, "logo.png")

COLOR_DISCOUNT_HIGH = "#23E1EF"
COLOR_OUT_OF_STOCK = "#D3D3D3"
COLOR_PRICE_OLD = "red"
COLOR_PRICE_NEW = "black"

IMAGE_WIDTH = 300
IMAGE_HEIGHT = 200
LIST_IMAGE_WIDTH = 120
LIST_IMAGE_HEIGHT = 80

SCHEMA_VERSION = 2

DISCOUNT_FILTERS = [
    ("Все диапазоны", None),
    ("0 — 12,99 %", (0, 12.99)),
    ("13 — 16,99 %", (13, 16.99)),
    ("17 % и более", (17, 100)),
]

SORT_OPTIONS = [
    ("Без сортировки", None, None),
    ("Цена ↑", "price", True),
    ("Цена ↓", "price", False),
    ("Количество ↑", "quantity", True),
    ("Количество ↓", "quantity", False),
]

ROLE_TITLES = {
    "guest": "Гость",
    "client": "Клиент",
    "manager": "Менеджер",
    "admin": "Администратор",
}
