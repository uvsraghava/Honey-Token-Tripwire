import mysql.connector

# --- CONFIGURATION ---
# Replace with your actual MySQL root password
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "Ra@160904" 
}

def setup_mysql_database():
    try:
        # Connect to MySQL server
        print("Connecting to MySQL Server...")
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()

        # 1. Create the database
        cursor.execute("CREATE DATABASE IF NOT EXISTS company_vault")
        cursor.execute("USE company_vault")

        # 2. Create the users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                email VARCHAR(255) NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                role VARCHAR(50) NOT NULL
            )
        ''')

        # 3. Clear old data (in case you run this script multiple times)
        cursor.execute("TRUNCATE TABLE users")

        # 4. Insert normal, boring employee data
        normal_users = [
            ('employee1@company.com', 'hash_83f2a', 'user'),
            ('employee2@company.com', 'hash_99x1b', 'user'),
            ('intern@company.com', 'hash_11b2c', 'user')
        ]
        cursor.executemany('INSERT INTO users (email, password_hash, role) VALUES (%s, %s, %s)', normal_users)

        # 5. INJECT THE HONEYTOKEN (The Trap)
        # We use scit.edu.in to make it an irresistible target for an attacker looking for admin access
        honeytoken = ('admin@scit.edu.in', 'MASTER_ADMIN_ACCESS_TOKEN_9921', 'superadmin')
        cursor.execute('INSERT INTO users (email, password_hash, role) VALUES (%s, %s, %s)', honeytoken)

        # Save the changes
        conn.commit()
        print("[SUCCESS] MySQL Database 'company_vault' created and Honeytoken injected.")

    except mysql.connector.Error as err:
        print(f"\n[ERROR] Could not connect to MySQL: {err}")
        print("Did you remember to put your correct MySQL password in the script? Is your MySQL server running?")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    setup_mysql_database()