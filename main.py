import operations
import reports
import sys
import getpass

def print_header(title):
    print("\n" + "=" * 40)
    print(f" {title}")
    print("=" * 40)

def login():
    print_header("LOGIN")
    username = input("Username: ")
    password = getpass.getpass("Password: ") # Secure password input
    if not password: # Fallback if getpass fails in some IDE terminals
        password = input("Password (visible): ")
    
    role = operations.login_user(username, password)
    if role:
        print(f"Welcome, {username}! ({role})")
        return role
    else:
        print("Invalid credentials.")
        return None

def register():
    print_header("REGISTER NEW USER")
    username = input("New Username: ")
    password = input("New Password: ")
    role = input("Role (Admin/Sales): ").title()
    if operations.register_user(username, password, role):
        print("User registered successfully.")
    else:
        print("Registration failed (Username might strictly exist).")

def admin_menu():
    while True:
        print_header("ADMIN DASHBOARD")
        print("1. Add Product")
        print("2. View Products")
        print("3. Delete Product")
        print("4. Update Stock")
        print("5. View Low Stock")
        print("6. View Reports")
        print("7. Add Customer") # Admin might also need to add customers? Or leave to Sales. Let's stick to prompt modules.
        # Prompt: "Product Management", "Inventory Management", "Reporting" -> Admin likely.
        # "Customer Management", "Order Processing", "Payment Tracking" -> Sales likely.
        # But Admin should arguably do everything. I'll stick to a clean separation for the demo but allow Admin to logout.
        print("0. Logout")
        
        choice = input("Enter choice: ")
        
        if choice == '1':
            name = input("Product Name: ")
            try:
                price = float(input("Price: "))
                operations.add_product(name, price)
            except ValueError:
                print("Invalid price.")
        elif choice == '2':
            products = operations.get_products()
            print(f"{'ID':<5} {'Name':<20} {'Price':<10} {'Qty':<10}")
            print("-" * 50)
            for p in products:
                print(f"{p['product_id']:<5} {p['product_name']:<20} {p['price']:<10} {p['quantity']:<10}")
        elif choice == '3':
            try:
                pid = int(input("Product ID to delete: "))
                operations.delete_product(pid)
            except ValueError:
                print("Invalid ID.")
        elif choice == '4':
            try:
                pid = int(input("Product ID: "))
                qty = int(input("Quantity to ADD: "))
                operations.update_inventory(pid, qty)
            except ValueError:
                print("Invalid input.")
        elif choice == '5':
            low_stock = operations.get_low_stock()
            print("LOW STOCK ALERTS:")
            for item in low_stock:
                print(item)
        elif choice == '6':
            reports_menu()
        elif choice == '7':
             # Admin adding customer convenience
            name = input("Name: ")
            email = input("Email: ")
            phone = input("Phone: ")
            operations.add_customer(name, email, phone)
        elif choice == '0':
            break
        else:
            print("Invalid choice.")

def reports_menu():
    while True:
        print_header("REPORTS")
        print("1. Monthly Revenue")
        print("2. Top Selling Products")
        print("3. Low Stock Products (Report)")
        print("0. Back")
        
        choice = input("Enter choice: ")
        if choice == '1':
            rev = reports.get_monthly_revenue()
            print("Year | Month | Revenue")
            for r in rev:
                print(f"{r['year']} | {r['month']} | {r['revenue']}")
        elif choice == '2':
            top = reports.get_top_selling_products()
            print("Product | Total Sold")
            for t in top:
                print(f"{t['product_name']} | {t['total_sold']}")
        elif choice == '3':
            low = reports.get_low_stock_products_report()
            print("Product | Quantity")
            for l in low:
                print(f"{l['product_name']} | {l['quantity']}")
        elif choice == '0':
            break

def sales_menu():
    while True:
        print_header("SALES DASHBOARD")
        print("1. Add Customer")
        print("2. View Customers")
        print("3. Place Order")
        print("4. View Payments")
        print("5. Customer Purchase History")
        print("0. Logout")
        
        choice = input("Enter choice: ")
        if choice == '1':
            name = input("Name: ")
            email = input("Email: ")
            phone = input("Phone: ")
            operations.add_customer(name, email, phone)
        elif choice == '2':
            custs = operations.get_customers()
            print(f"{'ID':<5} {'Name':<20} {'Email':<20}")
            for c in custs:
                print(f"{c['customer_id']:<5} {c['name']:<20} {c['email']:<20}")
        elif choice == '3':
            try:
                cid = int(input("Customer ID: "))
                pid = int(input("Product ID: "))
                qty = int(input("Quantity: "))
                operations.add_order(cid, pid, qty)
            except ValueError:
                print("Invalid input.")
        elif choice == '4':
            pay = operations.get_payments()
            for p in pay:
                print(p)
        elif choice == '5':
            try:
                cid = int(input("Customer ID: "))
                hist = reports.get_customer_purchase_history(cid)
                for h in hist:
                    print(h)
            except ValueError:
                print("Invalid ID.")
        elif choice == '0':
            break

def main():
    while True:
        print_header("MAIN MENU")
        print("1. Login")
        print("2. Register (First Run Setup)")
        print("0. Exit")
        
        choice = input("Enter choice: ")
        if choice == '1':
            role = login()
            if role and role.title() == 'Admin':
                admin_menu()
            elif role and role.title() == 'Sales':
                sales_menu()
            elif role:
                 print(f"Unknown role: {role}")
        elif choice == '2':
            register()
        elif choice == '0':
            print("Goodbye.")
            sys.exit()
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
