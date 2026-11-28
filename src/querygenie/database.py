import sqlite3
from pathlib import Path

def get_connection(database_path: str):
    Path(database_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(database_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def initialize_demo_database(database_path: str):
    with get_connection(database_path) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY, name TEXT NOT NULL,
            email TEXT, country TEXT, signup_date DATE
        );
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY, product_name TEXT NOT NULL,
            category TEXT, price REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
            order_date DATE, status TEXT
        );
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL REFERENCES orders(order_id),
            product_id INTEGER NOT NULL REFERENCES products(product_id),
            quantity INTEGER NOT NULL, unit_price REAL NOT NULL
        );
        """)
        if conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 0:
            conn.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?)", [
                (1,"Aarav Mehta","aarav@example.com","India","2024-01-12"),
                (2,"Mia Chen","mia@example.com","Singapore","2024-02-03"),
                (3,"Noah Smith","noah@example.com","USA","2024-02-19"),
                (4,"Isha Rao","isha@example.com","India","2024-03-11"),
                (5,"Lucas Silva","lucas@example.com","Brazil","2024-04-07"),
                (6,"Emma Wilson","emma@example.com","UK","2024-04-22"),
                (7,"Kabir Shah","kabir@example.com","India","2024-05-14"),
                (8,"Olivia Martin","olivia@example.com","France","2024-06-01")])
            conn.executemany("INSERT INTO products VALUES (?, ?, ?, ?)", [
                (1,"Wireless Mouse","Accessories",799),
                (2,"Mechanical Keyboard","Accessories",3499),
                (3,"USB-C Hub","Accessories",2199),
                (4,"27-inch Monitor","Displays",15999),
                (5,"Laptop Stand","Accessories",1299),
                (6,"Webcam Pro","Electronics",4999)])
            conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", [
                (101,1,"2024-07-02","delivered"),(102,2,"2024-07-05","delivered"),
                (103,1,"2024-07-18","delivered"),(104,3,"2024-08-01","shipped"),
                (105,4,"2024-08-09","delivered"),(106,5,"2024-08-17","cancelled"),
                (107,6,"2024-09-03","delivered"),(108,7,"2024-09-12","delivered"),
                (109,2,"2024-09-19","delivered"),(110,8,"2024-10-04","processing"),
                (111,4,"2024-10-21","delivered"),(112,1,"2024-11-02","delivered"),
                (113,7,"2024-11-14","shipped"),(114,3,"2024-11-23","delivered")])
            conn.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", [
                (1,101,1,2,799),(2,101,5,1,1299),(3,102,2,1,3499),
                (4,103,4,1,15999),(5,103,3,2,2199),(6,104,6,1,4999),
                (7,105,4,1,15999),(8,105,1,1,799),(9,106,2,1,3499),
                (10,107,3,1,2199),(11,107,5,2,1299),(12,108,1,3,799),
                (13,108,2,1,3499),(14,109,6,1,4999),(15,110,4,1,15999),
                (16,111,3,2,2199),(17,111,5,1,1299),(18,112,2,1,3499),
                (19,112,1,1,799),(20,113,6,1,4999),(21,114,4,1,15999)])

def get_schema_documents(database_path: str):
    docs = []
    with get_connection(database_path) as conn:
        tables = conn.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name
        """).fetchall()
        for row in tables:
            table = row["name"]
            cols = conn.execute(f'PRAGMA table_info("{table}")').fetchall()
            fks = conn.execute(f'PRAGMA foreign_key_list("{table}")').fetchall()
            col_text = ", ".join(f'{c["name"]} ({c["type"]})' for c in cols)
            rel_text = "; ".join(
                f'{table}.{fk["from"]} references {fk["table"]}.{fk["to"]}'
                for fk in fks
            ) or "No foreign-key relationships."
            docs.append({"id": table, "text": f"Table: {table}. Columns: {col_text}. Relationships: {rel_text}"})
    return docs

def execute_read_query(database_path: str, sql: str, max_rows: int = 100):
    uri = Path(database_path).resolve().as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.execute(sql)
        rows = cursor.fetchmany(max_rows + 1)
        columns = [d[0] for d in (cursor.description or [])]
        return columns, [dict(r) for r in rows[:max_rows]], len(rows) > max_rows
    finally:
        conn.close()
