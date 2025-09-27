import sqlite3

DB_NAME = "restoran.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    # Buat tabel sesuai kebutuhan
    cur.execute("""CREATE TABLE IF NOT EXISTS Products (
        productid INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price REAL NOT NULL,
        stock INTEGER DEFAULT 0
    )""")

    cur.execute("""CREATE TABLE IF NOT EXISTS Customer (
        customerid INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        email TEXT
    )""")

    cur.execute("""CREATE TABLE IF NOT EXISTS Orders (
        orderid INTEGER PRIMARY KEY AUTOINCREMENT,
        customerid INTEGER,
        orderdate TEXT,
        status TEXT,
        FOREIGN KEY(customerid) REFERENCES Customer(customerid)
    )""")

    cur.execute("""CREATE TABLE IF NOT EXISTS OrderItems (
        orderitemid INTEGER PRIMARY KEY AUTOINCREMENT,
        orderid INTEGER,
        productid INTEGER,
        quantity INTEGER,
        subtotal REAL,
        FOREIGN KEY(orderid) REFERENCES Orders(orderid),
        FOREIGN KEY(productid) REFERENCES Products(productid)
    )""")

    cur.execute("""CREATE TABLE IF NOT EXISTS Payment (
        paymentid INTEGER PRIMARY KEY AUTOINCREMENT,
        orderid INTEGER,
        method TEXT,
        amount REAL,
        paymentdate TEXT,
        status TEXT,
        FOREIGN KEY(orderid) REFERENCES Orders(orderid)
    )""")

    conn.commit()
    conn.close()
    print("Database berhasil dibuat/diupdate!")


 

if __name__ == "__main__":
    init_db()
