# 🛒 Sales & Inventory Management System

![Python](https://img.shields.io/badge/Python-3.12%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0%2B-4479A1?style=for-the-badge&logo=mysql&logoColor=white)
![Status](https://img.shields.io/badge/Status-Active-success?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

A robust, enterprise-grade **Sales and Inventory Management System** engineered for reliability and scalability. Built with **Python** and **MySQL**, this application implements a strict **3-tier architecture** to separate presentation, business logic, and data storage, ensuring clean code and maintainability.

---

## 📖 Table of Contents
- [✨ Key Features](#-key-features)
- [🏗 System Architecture](#-system-architecture)
- [🗄 Database Schema Design](#-database-schema-design)
- [📦 Technical Implementation Details](#-technical-implementation-details)
- [⚡ Performance & Scalability](#-performance--scalability)
- [💻 Installation & Setup Guide](#-installation--setup-guide)
- [📖 User Guide](#-user-guide)
- [🔧 Troubleshooting](#-troubleshooting)
- [🤝 Contributing](#-contributing)

---

## ✨ Key Features

### 🔐 Enterprise-Grade Security
- **RBAC (Role-Based Access Control)**: Strictly enforced access levels.
  - **Admin**: Full system control (Product/Inventory Management, Reports).
  - **Sales Executive**: Limited to customer interactions and order processing.
- **Secure Authentication**: Utilizing `SHA-256` hashing for password storage, ensuring credentials are never exposed even in case of a DB breach.
- **SQL Injection Prevention**: All inputs are sanitized via parameterized queries.

### 📦 Advanced Inventory Management
- **Automated Stock Tracking**: Inventory is deducted *instantaneously* upon order confirmation.
- **Intelligent Low Stock Handler**:
  - **Trigger-Based Monitoring**: A database trigger watches the `inventory` table 24/7.
  - **Auto-Alerts**: If stock < 5, an alert is automatically logged in `low_stock_alerts` without any application-level polling.

### 🧾 Transactional Order Processing
- **ACID Compliance**: Orders are processed using **MySQL Stored Procedures** wrapped in transactions.
  - **Atomicity**: The Order, Order Items, Payment, and Inventory updates happen as a single unit or not at all.
  - **Consistency**: Database constraints (Foreign Keys) ensure no orphan records.
  - **Isolation**: Concurrent orders do not corrupt stock counts.
  - **Durability**: Committed transactions are permanent.

---

## 🏗 System Architecture

The project follows the standard **3-Tier Architecture**:

### 1. Presentation Layer (UI)
- **File**: `main.py`
- **Role**: Handles user interaction via CLI.
- **Responsibility**: Collects input, validates data types, and displays formatted results. It contains **ZERO** business logic or SQL queries.

### 2. Business Logic Layer (BLL)
- **Files**: `operations.py`, `reports.py`
- **Role**: The brain of the application.
- **Responsibility**: Processes data, performs calculations (hashing passwords), and orchestrates calls to the database.

### 3. Data Access Layer (DAL)
- **Files**: `database.sql`, `db.py`
- **Role**: The storage and data integrity enforcer.
- **Responsibility**: Stores data, executes complex logic (Procedures, Triggers), and manages connections.

---

## � Database Schema Design

### Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    USERS {
        int user_id PK
        string username
        string password
        string role
    }
    CUSTOMERS {
        int customer_id PK
        string name
        string email
        string phone
    }
    PRODUCTS {
        int product_id PK
        string product_name
        decimal price
    }
    INVENTORY {
        int product_id PK, FK
        int quantity
    }
    ORDERS {
        int order_id PK
        int customer_id FK
        date order_date
    }
    ORDER_ITEMS {
        int item_id PK
        int order_id FK
        int product_id FK
        int quantity
    }
    PAYMENTS {
        int payment_id PK
        int order_id FK
        decimal amount
        date payment_date
    }
    LOW_STOCK_ALERTS {
        int alert_id PK
        int product_id FK
        date alert_date
    }

    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : includes
    PRODUCTS ||--|| INVENTORY : has
    ORDERS ||--|| PAYMENTS : generates
    PRODUCTS ||--o{ LOW_STOCK_ALERTS : triggers
```

---

## � Technical Implementation Details

### The Setup Script (`setup_db.py`)
This custom script is a robust utility that:
1.  Parses the `.sql` file, handling nuances like `DELIMITER //`.
2.  Connects to MySQL regardless of whether the database exists.
3.  Creates the DB, Tables, Users, and specialized constructs automatically.

### Stored Procedure Deep Dive: `add_order`
Instead of 4 separate Python execute calls, we use **one**:
```python
cursor.callproc('add_order', [cust_id, prod_id, qty])
```
This reduces network round-trips and locks the rows for the duration of the transaction, preventing race conditions (e.g., two users buying the last item simultaneously).

### Database Trigger: `low_stock_trigger`
```sql
CREATE TRIGGER low_stock_trigger AFTER UPDATE ON inventory
FOR EACH ROW
BEGIN
    IF NEW.quantity < 5 THEN
        INSERT INTO low_stock_alerts (product_id, alert_date) VALUES (NEW.product_id, CURDATE());
    END IF;
END
```
This ensures that alerts are generated even if the inventory is updated manually via SQL Workbench, not just through the app.

---

## ⚡ Performance & Scalability
- **Indexing**: Primary Keys are automatically indexed. Setting up Foreign Keys creates indexed constraints for fast joins.
- **Stored Procedures**: Pre-compiled SQL execution plans on the server side for faster execution of complex logic.
- **Connection Management**: The app opens and closes connections per operation to avoid resource leaks, suitable for CLI usage. For a web server, this would be upgraded to a Connection Pool.

---

## 💻 Installation & Setup Guide

### 1. Requirements
- **Python**: 3.8+
- **MySQL Server**: 8.0+
- **OS**: Windows, macOS, or Linux

### 2. Installation
```bash
# Clone the repository
git clone https://github.com/yourusername/SalesInventorySystem.git

# Navigate to directory
cd SalesInventorySystem

# Install Python dependencies
pip install -r requirements.txt
```

### 3. Database Initialization
Run the automated setup script. It will prompt for your MySQL root credentials.
```bash
python setup_db.py
```
> **Note**: If you get a "ModuleNotFoundError", ensure you ran the pip install command above.

### 4. Running the Application
```bash
python main.py
```

---

## � Troubleshooting

| Issue | Possible Cause | Solution |
| :--- | :--- | :--- |
| `ModuleNotFoundError: No module named 'mysql'` | Library missing | Run `pip install -r requirements.txt` |
| `Access Denied for user 'root'` | Wrong Password | Check your MySQL root password. Reset if necessary. |
| `Can't connect to MySQL server` | Server Down | Start MySQL via Service Manager (Windows) or `systemctl start mysql` (Linux). |
| `Authentication Plugin 'caching_sha2_password'` | Old Client | Upgrade `mysql-connector-python` with `pip install --upgrade mysql-connector-python`. |

---

## 📖 User Guide

### 🎬 Workflow: Selling a Product
1.  **Login** as a Sales Executive.
2.  **Register Customer**: If new, add their details.
3.  **Check Stock** (Optional): Ask Admin if stock is available? (Future feature: Sales view stock).
4.  **Place Order**: Enter Customer ID and Product ID. 
    *   *System checks stock automatically.*
    *   *If stock is sufficient, order is placed.*
    *   *Receipt is generated (Console output).*

### 🎬 Workflow: Restocking
1.  **Login** as Admin.
2.  **Check Alerts**: Option 5 shows low stock items.
3.  **Update Stock**: Option 4 to add new stock.
    *   *Alerts for that item are NOT auto-cleared (historical log), but stock is now sufficient.*

---

## 🤝 Contributing
1.  Fork the repo.
2.  Create your feature branch (`git checkout -b feature/NewFeature`).
3.  Commit your changes (`git commit -m 'Add NewFeature'`).
4.  Push to the branch (`git push origin feature/NewFeature`).
5.  Open a Pull Request.

---

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
**Developed by Swarnamoy Chandra**
