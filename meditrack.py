import psycopg2
import os
from datetime import datetime, timedelta
from tabulate import tabulate
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DB_HOST'),
    'database': os.getenv('DB_NAME'),
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD')
}

def create_database():
    connection = psycopg2.connect(**DB_CONFIG)
    cursor = connection.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS inventory (
        id SERIAL PRIMARY KEY,
        name TEXT NOT NULL,
        quantity REAL NOT NULL,
        unit TEXT NOT NULL,
        minimum_stock INTEGER NOT NULL,
        last_order_date TEXT NOT NULL,
        reorder_lead_days INTEGER NOT NULL,
        expiry_date TEXT NOT NULL,
        alert_date TEXT NOT NULL,
        monthly_usage REAL NOT NULL,
        supplier TEXT NOT NULL
    )
    """)
    connection.commit()
    connection.close()
    print("Database ready! ✅")


def add_reagents():
    """Add reagents to meditrack database"""
    name = input("Enter reagent name: ").strip()
    quantity = input("Enter quantity: ")
    unit = input("Enter the unit: ")
    minimum_stock = input("Enter the minimum stock level or alert level: ")
    monthly_usage = input("Enter your monthly usage quantity: ")
    supplier = input("Enter supplier name and telephone number: ")
    last_order_date = input("Enter your last order date (YYYY-MM-DD): ").strip()
    last_order_date = datetime.strptime(last_order_date, "%Y-%m-%d").strftime("%Y-%m-%d")
    reorder_lead_days = 30
    expiry_date = input("Enter expiry date on reagent (YYYY-MM-DD): ").strip()
    expiry_date_obj = datetime.strptime(expiry_date, "%Y-%m-%d")
    alert_date = (expiry_date_obj - timedelta(days=30)).strftime("%Y-%m-%d")
    expiry_date = expiry_date_obj.strftime("%Y-%m-%d")
    today = datetime.today()
    if today >= datetime.strptime(alert_date, "%Y-%m-%d"):
        print("⚠️  Reagent is within 30 days of expiry.")
    else:
        print("✅ Reagent is not yet within the alert period.")

    connection = psycopg2.connect(**DB_CONFIG)
    cursor = connection.cursor()
    cursor.execute("""
        INSERT INTO inventory 
        (name, quantity, unit, minimum_stock, last_order_date, 
        reorder_lead_days, expiry_date, alert_date, monthly_usage, supplier)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (name, quantity, unit, minimum_stock, last_order_date,
          reorder_lead_days, expiry_date, alert_date, monthly_usage, supplier))
    connection.commit()
    connection.close()
    print("Reagent added successfully! ✅")


def view_inventory():
    """View all inventory in the database"""
    connection = psycopg2.connect(**DB_CONFIG)
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM inventory")
    rows = cursor.fetchall()
    connection.close()
    if not rows:
        print("No items found in inventory")
    else:
        headers = ['ID', 'Name', 'Qty', 'Unit', 'Min Stock',
                   'Last Order', 'Reorder Days', 'Expiry Date',
                   'Alert Date', 'Usage/Mo', 'Supplier']
        print(tabulate(rows, headers=headers, tablefmt='fancy_grid'))

def update_stock():
    """Update stock in meditrack database"""
    name = input("Enter reagent name: ").strip()
    new_quantity = input("How many arrived: ").strip()
    today = datetime.today().strftime("%Y-%m-%d")
    
    connection = psycopg2.connect(**DB_CONFIG)
    cursor = connection.cursor()
    cursor.execute("""
    UPDATE inventory
    SET quantity = quantity + %s,
        last_order_date = %s
    WHERE name = %s
    """, (new_quantity, today, name))
    connection.commit()
    connection.close()
    print("Stock updated successfully! ✅")

def record_usage():
    """Record reagent usage in meditrack database"""
    name = input("Enter reagent name: ").strip()
    quantity_used = float(input("How many were used: ").strip())

    connection = psycopg2.connect(**DB_CONFIG)
    cursor = connection.cursor()

    # Step 1 - fetch current quantity first
    cursor.execute("SELECT quantity FROM inventory WHERE name = %s", (name,))
    result = cursor.fetchone()

    if not result:
        print(f"❌ Reagent '{name}' not found in inventory.")
    elif quantity_used > result[0]:
        print(f"❌ Cannot use {quantity_used}. Only {result[0]} in stock.")
    else:
        cursor.execute("""
            UPDATE inventory
            SET quantity = quantity - %s
            WHERE name = %s
        """, (quantity_used, name))
        connection.commit()
        
        # Fetch and display remaining stock
        cursor.execute("SELECT quantity FROM inventory WHERE name = %s", (name,))
        remaining = cursor.fetchone()
        print(f"✅ Usage recorded successfully!")
        print(f"📦 Remaining stock for {name}: {remaining[0]}")

    connection.close()

    
  
def check_expiry_alerts():
    """Check reagents expiring within 30 days"""
    thirty_days = (datetime.today() + timedelta(days=30)).strftime("%Y-%m-%d")
    
    connection = psycopg2.connect(**DB_CONFIG)
    cursor = connection.cursor()
    cursor.execute("""
        SELECT * FROM inventory 
        WHERE expiry_date <= %s
    """, (thirty_days,))
    rows = cursor.fetchall()
    connection.close()

    if not rows:
        print("✅ No items expiring within 30 days")
    else:
        print("⚠️  Items expiring within 30 days:")
        headers = ['ID', 'Name', 'Qty', 'Unit', 'Min Stock',
                   'Last Order', 'Reorder Days', 'Expiry Date',
                   'Alert Date', 'Usage/Mo', 'Supplier']
        print(tabulate(rows, headers=headers, tablefmt='fancy_grid'))
    
def check_alert_date():
    """Check reagents alert date, 30 days before expiry"""
    today = datetime.today().strftime("%Y-%m-%d")
    
    connection = psycopg2.connect(**DB_CONFIG)
    cursor = connection.cursor()
    cursor.execute("""
        SELECT * FROM inventory 
        WHERE alert_date <= %s
    """, (today,))
    rows = cursor.fetchall()
    connection.close()

    if not rows:
        print("✅ No items found in alert days")
    else:
        print("⚠️  Items are in alert days of expiry :")
        headers = ['ID', 'Name', 'Qty', 'Unit', 'Min Stock',
                   'Last Order', 'Reorder Days', 'Expiry Date',
                   'Alert Date', 'Usage/Mo', 'Supplier']
        print(tabulate(rows, headers=headers, tablefmt='fancy_grid'))

def check_reorder_alerts():
    """Check reagents that need reordering"""
    connection = psycopg2.connect(**DB_CONFIG)
    cursor = connection.cursor()
    cursor.execute("""
        SELECT * FROM inventory
        WHERE quantity <= minimum_stock
    """)
    rows = cursor.fetchall()
    connection.close()

    if not rows:
        print("✅ All reagents are sufficiently stocked")
    else:
        print("⚠️  These reagents need reordering now:")
        headers = ['ID', 'Name', 'Qty', 'Unit', 'Min Stock',
                   'Last Order', 'Reorder Days', 'Expiry Date',
                   'Alert Date', 'Usage/Mo', 'Supplier']
        print(tabulate(rows, headers=headers, tablefmt='fancy_grid'))


def monthly_usage_report():
    """Check monthly usage report"""
    connection = psycopg2.connect(**DB_CONFIG)
    cursor = connection.cursor()
    cursor.execute("""
        SELECT * FROM inventory
        ORDER BY monthly_usage DESC
    """)
    rows = cursor.fetchall()
    connection.close()

    if not rows:
        print("✅ No Reagent found")
    else:
        print("📊 Monthly Reagent Usage Report — Highest to Lowest:")
        headers = ['ID', 'Name', 'Qty', 'Unit', 'Min Stock',
                   'Last Order', 'Reorder Days', 'Expiry Date',
                   'Alert Date', 'Usage/Mo', 'Supplier']
        print(tabulate(rows, headers=headers, tablefmt='fancy_grid'))

def search_item():
    """Find a specific reagent by name"""
    name = input("Enter reagent name to search: ").strip()
    search = f"%{name}%"
    
    connection = psycopg2.connect(**DB_CONFIG)
    cursor = connection.cursor()
    cursor.execute("""
        SELECT * FROM inventory
        WHERE name ILIKE %s
    """, (search,))
    rows = cursor.fetchall()
    connection.close()

    if not rows:
        print(" No reagent found")
    else:
        print("✅  Reagent found:")
        headers = ['ID', 'Name', 'Qty', 'Unit', 'Min Stock',
                   'Last Order', 'Reorder Days', 'Expiry Date',
                   'Alert Date', 'Usage/Mo', 'Supplier']
        print(tabulate(rows, headers=headers, tablefmt='fancy_grid'))

def main_menu():
    """Main menu"""
    while True:
        print("\n===== MediTrack =====")
        print("1. View Full Inventory")
        print("2. Add Reagent")
        print("3. Update Stock")
        print("4. Record Usage")
        print("5. Check Expiry Alerts")
        print("6. Check Alert Date")
        print("7. Check Reorder Alerts")
        print("8. View Monthly Usage Report")
        print("9. Search Item")
        print("10. Exit")

        choice = input("Enter your choice: ")

        if choice == '1':
            view_inventory()
        elif choice == '2':
            add_reagents()
        elif choice == '3':
            update_stock()  
        elif choice == '4':
            record_usage()
        elif choice == '5':
            check_expiry_alerts()
        elif choice == '6':
            check_alert_date()
        elif choice == '7':
            check_reorder_alerts()
        elif choice == '8':
            monthly_usage_report()
        elif choice == '9':
            search_item()
        elif choice == '10':
            print("Exiting MediTrack. Have a nice day! 👋")
            break
        else:
            print("Invalid choice. Please choose 1-10.")

if __name__ == "__main__":
    create_database()
    main_menu()