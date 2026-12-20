USE technodom_db;

INSERT INTO categories (id, name) VALUES
(1, 'Крупная бытовая техника'),
(2, 'Техника для кухни'),
(3, 'Техника для дома и уборки'),
(4, 'Климатическая техника'),
(5, 'Техника для красоты и здоровья');

INSERT INTO manufacturers (id, name, country) VALUES
(1, 'Bosch', 'Германия'),
(2, 'LG', 'Южная Корея'),
(3, 'Haier', 'Китай'),
(4, 'Beko', 'Турция'),
(5, 'Polaris', 'Россия');

INSERT INTO suppliers (id, name, phone, email) VALUES
(1, 'ТехноОптЮг', '+7 900 111-22-33', 'sales@technooptyug.example'),
(2, 'ЭлектроТрейд', '+7 900 222-33-44', 'info@electrotrade.example'),
(3, 'БТ-Дистрибуция', '+7 900 333-44-55', 'order@btdist.example');

INSERT INTO products (id, article, name, description, category_id, manufacturer_id, supplier_id, price, unit, stock, discount, image_path) VALUES
(1, 'BT-101', 'Холодильник двухкамерный LG GA-B459', 'Система No Frost, объём 341 л, инверторный компрессор', 1, 2, 1, 45000.00, 'шт.', 12, 10, 'picture.png'),
(2, 'BT-102', 'Стиральная машина Bosch WGA142', 'Загрузка 9 кг, 1200 об/мин, класс A+++', 1, 1, 2, 52000.00, 'шт.', 8, 0, 'picture.png'),
(3, 'KT-201', 'Микроволновая печь Haier HMB-MM207', 'Объём 20 л, мощность 700 Вт, механическое управление', 2, 3, 1, 6500.00, 'шт.', 25, 5, 'picture.png'),
(4, 'KT-202', 'Электрочайник Polaris PWK 1759', 'Объём 1.7 л, стекло, подсветка, 2200 Вт', 2, 5, 3, 2400.00, 'шт.', 40, 0, 'picture.png'),
(5, 'HM-301', 'Робот-пылесос Polaris PVCR 3200', 'Сухая и влажная уборка, Li-Ion 2600 мАч', 3, 5, 2, 14900.00, 'шт.', 15, 15, 'picture.png'),
(6, 'HM-302', 'Утюг паровой Beko SIM 3124', 'Мощность 2400 Вт, керамическая подошва', 3, 4, 3, 3200.00, 'шт.', 30, 0, 'picture.png'),
(7, 'CL-401', 'Сплит-система Haier HSU-09HPL', 'Площадь до 25 кв.м, охлаждение/обогрев', 4, 3, 1, 28500.00, 'шт.', 10, 7, 'picture.png'),
(8, 'CL-402', 'Увлажнитель воздуха Polaris PUH 4550', 'Ультразвуковой, бак 4.5 л, гигрометр', 4, 5, 3, 4100.00, 'шт.', 22, 0, 'picture.png'),
(9, 'BH-501', 'Фен для волос Bosch PHD5987', 'Мощность 2200 Вт, ионизация, 2 насадки', 5, 1, 2, 3900.00, 'шт.', 19, 10, 'picture.png'),
(10, 'BH-502', 'Электрическая зубная щётка Polaris PETB', '5 режимов чистки, 3 насадки в комплекте', 5, 5, 3, 2900.00, 'шт.', 35, 0, 'picture.png');

-- Соль + SHA256(соль + пароль):
-- admin: Admin123!   | manager: Manager123! | client: Client123! | client2: Client123!
INSERT INTO users (id, full_name, login, password_hash, role) VALUES
(1, 'Иванов Иван Сергеевич', 'admin', CONCAT('salt01:', SHA2('salt01Admin123!', 256)), 'Администратор'),
(2, 'Петрова Анна Олеговна', 'manager', CONCAT('salt02:', SHA2('salt02Manager123!', 256)), 'Менеджер'),
(3, 'Сидоров Павел Ильич', 'client', CONCAT('salt03:', SHA2('salt03Client123!', 256)), 'Клиент'),
(4, 'Кузнецова Елена Викторовна', 'client2', CONCAT('salt04:', SHA2('salt04Client123!', 256)), 'Клиент'),
(5, 'Гость', 'guest', '', 'Гость');

INSERT INTO pickup_points (id, address, phone) VALUES
(1, 'г. Ростов-на-Дону, ул. Большая Садовая, 45', '+7 900 400-00-01'),
(2, 'г. Ростов-на-Дону, пр-т Будённовский, 80', '+7 900 400-00-02'),
(3, 'г. Батайск, ул. Кирова, 12', '+7 900 400-00-03');

INSERT INTO orders (id, order_number, user_id, pickup_id, order_date, delivery_date, status) VALUES
(1, 'ORD-1001', 3, 1, '2026-10-15', '2026-10-18', 'Выдан'),
(2, 'ORD-1002', 3, 2, '2026-10-16', '2026-10-20', 'В обработке'),
(3, 'ORD-1003', 4, 3, '2026-10-17', '2026-10-19', 'Новый');

INSERT INTO order_items (id, order_id, product_id, quantity, price_at_order) VALUES
(1, 1, 3, 1, 6500.00),
(2, 1, 4, 1, 2400.00),
(3, 2, 6, 1, 3200.00),
(4, 2, 8, 1, 4100.00),
(5, 3, 7, 1, 28500.00),
(6, 3, 9, 1, 3900.00);
-- Товар id=10 (BH-502) ни в один заказ не входит (для демонстрации удаления)
