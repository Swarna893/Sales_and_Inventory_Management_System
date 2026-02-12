from db import connect_db
import mysql.connector

def get_monthly_revenue():
    """
    Returns monthly revenue report.
    """
    conn = connect_db()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        query = """
        SELECT YEAR(payment_date) as year, MONTHNAME(payment_date) as month, SUM(amount) as revenue
        FROM payments
        GROUP BY YEAR(payment_date), MONTH(payment_date)
        ORDER BY year DESC, MONTH(payment_date) DESC
        """
        cursor.execute(query)
        return cursor.fetchall()
    finally:
        conn.close()

def get_top_selling_products():
    """
    Returns top selling products based on quantity.
    """
    conn = connect_db()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        query = """
        SELECT p.product_name, SUM(oi.quantity) as total_sold
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        GROUP BY oi.product_id
        ORDER BY total_sold DESC
        LIMIT 10
        """
        cursor.execute(query)
        return cursor.fetchall()
    finally:
        conn.close()

def get_low_stock_products_report():
    """
    Returns products with stock < 5.
    """
    conn = connect_db()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        query = """
        SELECT p.product_name, i.quantity
        FROM inventory i
        JOIN products p ON i.product_id = p.product_id
        WHERE i.quantity < 5
        """
        cursor.execute(query)
        return cursor.fetchall()
    finally:
        conn.close()

def get_customer_purchase_history(customer_id):
    """
    Returns purchase history for a specific customer.
    """
    conn = connect_db()
    if not conn: return []
    try:
        cursor = conn.cursor(dictionary=True)
        query = """
        SELECT o.order_id, o.order_date, p.amount 
        FROM orders o 
        JOIN payments p ON o.order_id = p.order_id 
        WHERE o.customer_id = %s
        ORDER BY o.order_date DESC
        """
        cursor.execute(query, (customer_id,))
        return cursor.fetchall()
    finally:
        conn.close()
