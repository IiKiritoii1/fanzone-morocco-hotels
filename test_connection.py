import mysql.connector

def test_mysql_connection():
    """Test MySQL connection with different configurations"""
    configs = [
        {'user': 'root', 'password': 'password', 'host': 'localhost'},
        {'user': 'root', 'password': '', 'host': 'localhost'},
        {'user': 'root', 'password': 'root', 'host': 'localhost'},
        {'user': 'root', 'password': None, 'host': 'localhost'},
    ]
    
    for config in configs:
        try:
            print(f"Trying: user={config['user']}, password={config['password'] or 'empty'}")
            conn = mysql.connector.connect(**config)
            print(f"✓ Success! MySQL version: {conn.get_server_info()}")
            
            # Check databases
            cursor = conn.cursor()
            cursor.execute("SHOW DATABASES")
            databases = cursor.fetchall()
            print(f"Available databases: {[db[0] for db in databases]}")
            
            conn.close()
            return config
        except mysql.connector.Error as e:
            print(f"✗ Failed: {e}")
    
    return None

if __name__ == "__main__":
    print("Testing MySQL connections...")
    working_config = test_mysql_connection()
    
    if working_config:
        print(f"\nWorking configuration found!")
        print(f"Add this to your .env file:")
        print(f"DB_USER={working_config['user']}")
        print(f"DB_PASSWORD={working_config['password'] or ''}")
    else:
        print("\nNo working configuration found.")
        print("\nTroubleshooting steps:")
        print("1. Make sure MySQL is running: net start mysql80")
        print("2. Check your MySQL password")
        print("3. Try connecting with MySQL Workbench or phpMyAdmin")