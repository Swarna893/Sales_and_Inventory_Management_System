import mysql.connector
from mysql.connector import Error
import os
import getpass

def execute_sql_script(cursor, script_file):
    print(f"Executing {script_file}...")
    with open(script_file, 'r') as f:
        content = f.read()

    # Simple parser for SQL with DELIMITER support
    statements = []
    delimiter = ';'
    stmt = ''
    
    lines = content.splitlines()
    for line in lines:
        line = line.strip()
        if not line or line.startswith('--'):
            continue
            
        if line.startswith('DELIMITER'):
            delimiter = line.split()[1]
            continue
            
        stmt += line + " "
        
        if stmt.endswith(delimiter) or stmt.endswith(delimiter + " "):
            # Remove delimiter from the end
            clean_stmt = stmt.strip()
            if clean_stmt.endswith(delimiter):
                clean_stmt = clean_stmt[:-len(delimiter)]
            
            statements.append(clean_stmt)
            stmt = ''
            
    for sql in statements:
        if not sql.strip(): continue
        try:
            cursor.execute(sql)
            # print(f"Executed: {sql[:50]}...")
        except Error as e:
            print(f"Error executing statement: {e}")
            print(f"Statement: {sql}")

def main():
    print("Database Setup Script")
    print("---------------------")
    
    # Get credentials
    host = input("MySQL Host [localhost]: ") or "localhost"
    user = input("MySQL Username [root]: ") or "root"
    password = getpass.getpass("MySQL Password (leave empty if none): ")
    
    try:
        # Connect to MySQL Server (no DB selected yet)
        conn = mysql.connector.connect(
            host=host,
            user=user,
            password=password
        )
        
        if conn.is_connected():
            print("Connected to MySQL Server.")
            cursor = conn.cursor()
            
            # Execute database.sql
            # Assuming database.sql is in the same folder
            script_path = "database.sql"
            if os.path.exists(script_path):
                execute_sql_script(cursor, script_path)
                print("\n✅ Database setup completed successfully!")
            else:
                print(f"❌ Error: {script_path} not found.")
            
            cursor.close()
            conn.close()
            
    except Error as e:
        print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    main()
