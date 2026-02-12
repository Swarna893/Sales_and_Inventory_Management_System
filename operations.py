import mysql.connector
from db import connect_db
import hashlib

# -----------------
# Authentication
# -----------------

def login_user(username, password):
    """
    Authenticates a user.
    Returns the user's role if successful, else None.
    """
    conn = connect_db()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(dictionary=True)
        # In a real system, use bcrypt. Here we use SHA256 for basic security as per requirements.
        hashed_pw = hashlib.sha256(password.encode()).hexdigest()
        
        query = "SELECT role FROM users WHERE username = %s AND password = %s"
        cursor.execute(query, (username, hashed_pw))
        user = cursor.fetchone()
        
        if user:
            return user['role']
        return None
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def register_user(username, password, role):
    """
    Registers a new user (Helper for setup).
    """
    conn = connect_db()
    if not conn:
        return False
        
    try:
        cursor = conn.cursor()
        hashed_pw = hashlib.sha256(password.encode()).hexdigest()
        query = "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)"
        cursor.execute(query, (username, hashed_pw, role))
        conn.commit()
        return True
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return False
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

# -----------------
# Customer Management
# -----------------

def add_customer(name, email, phone):
    conn = connect_db()
    if not conn: return
    try:
        cursor = conn.cursor()
        query = "INSERT INTO customers (name, email, phone) VALUES (%s, %s, %s)"
        cursor.execute(query, (name, email, phone))
        conn.commit()
        print("Customer added successfully.")
    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        conn.close()

def get_customers():
    conn = connect_db()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customers")
        return cursor.fetchall()
    finally:
        conn.close()

def delete_customer(customer_id):
    conn = connect_db()
    if not conn: return
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM customers WHERE customer_id = %s", (customer_id,))
        conn.commit()
        print("Customer deleted.")
    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        conn.close()

# -----------------
# Product Management
# -----------------

def add_product(name, price):
    conn = connect_db()
    if not conn: return
    try:
        cursor = conn.cursor()
        query = "INSERT INTO products (product_name, price) VALUES (%s, %s)"
        cursor.execute(query, (name, price))
        prod_id = cursor.lastrowid
        
        # Initialize inventory to 0 for the new product
        cursor.execute("INSERT INTO inventory (product_id, quantity) VALUES (%s, 0)", (prod_id,))
        
        conn.commit()
        print(f"Product '{name}' added successfully.")
    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        conn.close()

def get_products():
    conn = connect_db()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT p.product_id, p.product_name, p.price, i.quantity FROM products p LEFT JOIN inventory i ON p.product_id = i.product_id")
        return cursor.fetchall()
    finally:
        conn.close()

def delete_product(product_id):
    conn = connect_db()
    if not conn: return
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM products WHERE product_id = %s", (product_id,))
        conn.commit()
        print("Product deleted.")
    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        conn.close()

# -----------------
# Inventory Management
# -----------------

def update_inventory(product_id, quantity):
    """
    Updates stock quantity (Set OR Add).
    Let's assume usage is to ADD stock as per 'Update stock' usually implying restocking.
    But 'Update stock' could also mean 'Set to X'. 
    We will implement 'ADD' logic (restocking).
    """
    conn = connect_db()
    if not conn: return
    try:
        cursor = conn.cursor()
        query = "UPDATE inventory SET quantity = quantity + %s WHERE product_id = %s"
        cursor.execute(query, (quantity, product_id))
        conn.commit()
        print("Inventory updated.")
    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        conn.close()

def get_low_stock():
    """
    Returns products in low_stock_alerts.
    """
    conn = connect_db()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT l.alert_id, p.product_name, l.alert_date 
            FROM low_stock_alerts l 
            JOIN products p ON l.product_id = p.product_id
        """
        cursor.execute(query)
        return cursor.fetchall()
    finally:
        conn.close()

# -----------------
# Order Processing
# -----------------

def add_order(cust_id, prod_id, qty):
    conn = connect_db()
    if not conn: return
    try:
        cursor = conn.cursor()
        # Call Stored Procedure
        cursor.callproc('add_order', [cust_id, prod_id, qty])
        conn.commit()
        print("Order placed successfully.")
    except mysql.connector.Error as err:
        print(f"Error placing order: {err}")
    finally:
        conn.close()

# -----------------
# Payment Tracking
# -----------------

def get_payments():
    conn = connect_db()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM payments")
        return cursor.fetchall()
    finally:
        conn.close()
