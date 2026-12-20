USE technodom_db;

ALTER TABLE orders
    ADD COLUMN personal_discount_percent INT NOT NULL DEFAULT 0 CHECK (personal_discount_percent >= 0 AND personal_discount_percent <= 100),
    ADD COLUMN personal_discount_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    ADD COLUMN total_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00;

-- Пересчёт существующих заказов по правилам п. 4.1 и п. 4.2
UPDATE orders SET personal_discount_percent = 0, personal_discount_amount = 0.00, total_amount = 8575.00 WHERE id = 1;
UPDATE orders SET personal_discount_percent = 5, personal_discount_amount = 365.00, total_amount = 6935.00 WHERE id = 2;
UPDATE orders SET personal_discount_percent = 0, personal_discount_amount = 0.00, total_amount = 30015.00 WHERE id = 3;
