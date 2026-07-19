import time
import os
import requests
import mysql.connector

HONEYTOKEN_EMAIL = "admin@scit.edu.in"
LOG_FILE = "database_audit.log"
NTFY_CHANNEL = "scit_alpha_alert_99" 

# --- DATABASE CONFIGURATION ---
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "Ra@160904" # Put your password or "" here
}

def execute_kill_switch():
    """Actively reaches into the database and locks the compromised assets."""
    print("⚡ INITIATING AUTOMATED KILL SWITCH ⚡")
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        # Scramble the password and lock the account role
        cursor.execute('''
            UPDATE company_vault.users 
            SET password_hash = 'LOCKED_BY_WATCHMAN_PROTOCOL', role = 'ACCOUNT_FROZEN' 
            WHERE email = %s
        ''', (HONEYTOKEN_EMAIL,))
        
        conn.commit()
        print("🔒 KILL SWITCH SUCCESS: Asset scrambled and account frozen.")
        
    except mysql.connector.Error as err:
        print(f"[ERROR] Kill Switch Failed: {err}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

def get_geo_location(ip_address):
    """Queries a global database to find the physical location of the IP"""
    try:
        response = requests.get(f"http://ip-api.com/json/{ip_address}").json()
        if response['status'] == 'success':
            return f"{response['city']}, {response['country']} (ISP: {response['isp']})"
        return "Location Unverifiable"
    except Exception:
        return "GeoIP Lookup Failed"

def send_push_notification(log_line, ip_address, location):
    """Fires a high-priority alert to the cloud with geographic data"""
    url = f"https://ntfy.sh/{NTFY_CHANNEL}"
    
    headers = {
        "Title": f"CRITICAL: Breach from {location.split(',')[0]}",
        "Priority": "urgent",
        "Tags": "rotating_light,earth_asia"
    }
    
    data = f"Unauthorized Honeytoken Access!\n\nAttacker IP: {ip_address}\nLocation: {location}\n\nAction: KILL SWITCH DEPLOYED\n\nRaw Log:\n{log_line}"
    
    try:
        requests.post(url, data=data, headers=headers)
        print(f"[INFO] Threat Intel paged. Attacker traced to: {location}")
    except Exception as e:
        print(f"[ERROR] Failed to send cloud alert: {e}")

def trigger_alert(log_line):
    """The local terminal lockdown sequence"""
    print("\n" + "="*60)
    print("🚨 CRITICAL SECURITY ALERT: HONEYTOKEN TRIGGERED 🚨")
    print("="*60)
    
    ip_address = "Unknown"
    if "IP: " in log_line:
        ip_address = log_line.split("IP: ")[1].split(" | ")[0]
        
    print(f"Tracing attacker IP: {ip_address}...")
    location = get_geo_location(ip_address)
    
    print(f"Origin Location: {location}")
    print("="*60 + "\n")
    
    # 1. Page the SOC
    send_push_notification(log_line.strip(), ip_address, location)
    
    # 2. Execute the active retaliation!
    execute_kill_switch()
    print("="*60 + "\n")

def monitor_logs():
    """The background daemon that reads the audit file in real-time"""
    print(f"🛡️  Watchman Engine Active. Guarding '{HONEYTOKEN_EMAIL}' with Kill Switch Enabled...")
    
    if not os.path.exists(LOG_FILE):
        open(LOG_FILE, 'a').close()

    with open(LOG_FILE, "r") as file:
        file.seek(0, os.SEEK_END) 

        while True:
            line = file.readline()
            if not line:
                time.sleep(1) 
                continue
            
            if HONEYTOKEN_EMAIL in line:
                trigger_alert(line)

if __name__ == "__main__":
    try:
        monitor_logs()
    except KeyboardInterrupt:
        print("\nWatchman Engine offline.")