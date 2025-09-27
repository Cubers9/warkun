import sqlite3

DB_NAME = "restoran.db"

menu_items = [
    ("Ayam Wek Wek Nasi", 12000, 50),
    ("Pecel Ayam Nasi", 17000, 50),
    ("Ayam Bakar Nasi", 17000, 50),
    ("Soto Ayam Nasi", 12000, 50),
    ("Soto Daging Nasi", 16000, 50),
    ("Sop Ayam Nasi", 12000, 50),
    ("Mie Tek-Tek Goreng/Rebus", 12000, 50),
    ("Nasi Goreng", 12000, 50),
    ("Nasi Goreng Spesial", 16000, 50),
    ("Kwetiau", 12000, 50),
    ("Indomie RBS-GRG", 10000, 50),
    ("Kopi Panas", 5000, 100),
    ("Kopi Dingin", 6000, 100),
    ("Aneka Minuman Dingin", 8000, 100)
]

def seed_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    for name, price, stock in menu_items:
        cur.execute("INSERT INTO Products (name, price, stock) VALUES (?, ?, ?)", (name, price, stock))
    conn.commit()
    conn.close()
    print("✅ Menu berhasil dimasukkan ke database!")

if __name__ == "__main__":
    seed_db()
