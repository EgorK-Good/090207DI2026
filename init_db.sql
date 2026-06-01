-- База данных книжного магазина (3NF), 09.02.07, вариант 1

CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    login TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('client', 'manager', 'admin'))
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS suppliers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS order_statuses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category_id INTEGER NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    manufacturer TEXT NOT NULL DEFAULT '',
    supplier_id INTEGER NOT NULL,
    price REAL NOT NULL CHECK (price >= 0),
    unit TEXT NOT NULL DEFAULT 'шт.',
    quantity INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    discount REAL NOT NULL DEFAULT 0 CHECK (discount >= 0 AND discount <= 100),
    image_path TEXT,
    FOREIGN KEY (category_id) REFERENCES categories (id),
    FOREIGN KEY (supplier_id) REFERENCES suppliers (id)
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article TEXT NOT NULL,
    status_id INTEGER NOT NULL,
    pickup_address TEXT NOT NULL,
    order_date TEXT NOT NULL,
    delivery_date TEXT NOT NULL,
    product_id INTEGER,
    FOREIGN KEY (status_id) REFERENCES order_statuses (id),
    FOREIGN KEY (product_id) REFERENCES products (id)
);

INSERT INTO schema_version (version) VALUES (2);

INSERT INTO users (login, password, full_name, role) VALUES
    ('client', 'client', 'Иванов Иван Иванович', 'client'),
    ('manager', 'manager', 'Петров Пётр Петрович', 'manager'),
    ('admin', 'admin', 'Сидоров Сидор Сидорович', 'admin');

INSERT INTO categories (name) VALUES
    ('Роман'),
    ('Поэзия'),
    ('Классика'),
    ('Учебная литература');

INSERT INTO suppliers (name) VALUES
    ('ООО «Книготорг»'),
    ('ИП Смирнов'),
    ('ООО «Библио-Снаб»');

INSERT INTO order_statuses (name) VALUES
    ('Новый'),
    ('В обработке'),
    ('Готов к выдаче'),
    ('Выдан'),
    ('Отменён');

INSERT INTO products (
    name, category_id, description, manufacturer, supplier_id,
    price, unit, quantity, discount, image_path
) VALUES
    (
        'Война и мир',
        1,
        'Роман-эпопея Льва Толстого.',
        'АСТ',
        1,
        890.00,
        'шт.',
        12,
        5,
        NULL
    ),
    (
        'Преступление и наказание',
        1,
        'Роман Фёдора Достоевского.',
        'Эксмо',
        1,
        650.00,
        'шт.',
        8,
        15,
        NULL
    ),
    (
        'Мастер и Маргарита',
        1,
        'Роман Михаила Булгакова.',
        'АСТ',
        2,
        720.00,
        'шт.',
        0,
        30,
        NULL
    ),
    (
        'Евгений Онегин',
        2,
        'Роман в стихах Александра Пушкина.',
        'Просвещение',
        3,
        420.00,
        'шт.',
        25,
        0,
        NULL
    ),
    (
        'Отцы и дети',
        3,
        'Роман Ивана Тургенева.',
        'Эксмо',
        1,
        550.00,
        'шт.',
        5,
        18,
        NULL
    ),
    (
        'Словарь иностранных слов',
        4,
        'Справочное издание для школьников.',
        'Дрофа',
        3,
        380.00,
        'шт.',
        3,
        0,
        NULL
    );

INSERT INTO orders (article, status_id, pickup_address, order_date, delivery_date, product_id) VALUES
    ('BK-001', 1, 'г. Москва, ул. Ленина, 10', '2026-05-01', '2026-05-10', 1),
    ('BK-002', 3, 'г. Москва, пр. Мира, 25', '2026-05-15', '2026-05-20', 2);
