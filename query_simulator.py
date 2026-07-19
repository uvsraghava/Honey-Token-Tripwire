import mysql.connector
import datetime
import random

# --- CONFIGURATION ---
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "Ra@160904" # Put your password or "" here
}

# A list of random global IPs to simulate attacks from different countries
FAKE_IPS = ["82.102.15.54", "176.113.115.158", "114.119.133.155", "103.145.13.141", "203.0.113.45"]

def search_database(email_query):
    # Simulate grabbing the user's IP address from their web browser
    attacker_ip = random.choice(FAKE_IPS)

    # 1. THE UPGRADED AUDIT LOG (Now includes IP)
    with open("database_audit.log", "a") as log_file:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_file.write(f"[{timestamp}] IP: {attacker_ip} | QUERY: SELECT * FROM users WHERE email='{email_query}'\n")

    # 2. THE SEARCH
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM company_vault.users WHERE email = %s", (email_query,))
        result = cursor.fetchone()
        
        if result:
            print(f"[RESULT] Data found: Email={result[1]}, Role={result[3]}")
        else:
            print("[RESULT] No user found with that email.")
            
    except mysql.connector.Error as err:
        print(f"Database Error: {err}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    print("--- Corporate Employee Directory ---")
    target = input("Enter employee email to search: ")
    search_database(target)