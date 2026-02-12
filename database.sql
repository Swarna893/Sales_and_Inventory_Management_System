CREATE DATABASE IF NOT EXISTS sales_inventory_db;
USE sales_inventory_db;

-- 1. Users Table
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    role VARCHAR(20) NOT NULL
);

-- 2. Customers Table
CREATE TABLE IF NOT EXISTS customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20)
);

-- 3. Products Table
CREATE TABLE IF NOT EXISTS products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    price DECIMAL(10,2) NOT NULL
);

-- 4. Inventory Table
CREATE TABLE IF NOT EXISTS inventory (
    product_id INT PRIMARY KEY,
    quantity INT NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- 5. Orders Table
CREATE TABLE IF NOT EXISTS orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date DATE NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- 6. Order Items Table
CREATE TABLE IF NOT EXISTS order_items (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- 7. Payments Table
CREATE TABLE IF NOT EXISTS payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    payment_date DATE NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE
);

-- 8. Low Stock Alerts Table
CREATE TABLE IF NOT EXISTS low_stock_alerts (
    alert_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    alert_date DATE NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- Stored Procedure: add_order
-- ---------------------------------------------------------
DELIMITER //

CREATE PROCEDURE IF NOT EXISTS add_order(
    IN p_cust_id INT,
    IN p_prod_id INT,
    IN p_qty INT
)
BEGIN
    DECLARE v_price DECIMAL(10,2);
    DECLARE v_total DECIMAL(10,2);
    DECLARE v_order_id INT;
    DECLARE v_current_stock INT;
    
    -- Check stock
    SELECT quantity INTO v_current_stock FROM inventory WHERE product_id = p_prod_id;
    
    IF v_current_stock >= p_qty THEN
        -- Get Product Price
        SELECT price INTO v_price FROM products WHERE product_id = p_prod_id;
        
        -- Calculate Total
        SET v_total = v_price * p_qty;
        
        -- Start Transaction (handled implicitly or explicitly depending on engine, doing logic here)
        START TRANSACTION;

        -- Insert Order
        INSERT INTO orders (customer_id, order_date) VALUES (p_cust_id, CURDATE());
        SET v_order_id = LAST_INSERT_ID();

        -- Insert Order Item
        INSERT INTO order_items (order_id, product_id, quantity) VALUES (v_order_id, p_prod_id, p_qty);

        -- Insert Payment
        INSERT INTO payments (order_id, amount, payment_date) VALUES (v_order_id, v_total, CURDATE());

        -- Update Inventory
        UPDATE inventory SET quantity = quantity - p_qty WHERE product_id = p_prod_id;
        
        COMMIT;
    ELSE
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Insufficient stock';
    END IF;
END //

DELIMITER ;

-- ---------------------------------------------------------
-- Trigger: low_stock_trigger
-- ---------------------------------------------------------
DELIMITER //

CREATE TRIGGER IF NOT EXISTS low_stock_trigger
AFTER UPDATE ON inventory
FOR EACH ROW
BEGIN
    IF NEW.quantity < 5 THEN
        INSERT INTO low_stock_alerts (product_id, alert_date) VALUES (NEW.product_id, CURDATE());
    END IF;
END //

DELIMITER ;
