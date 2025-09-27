import sqlite3

DB_NAME = "restoran.db"

def main():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT productid, name FROM Products")
    products = cur.fetchall()

    for pid, name in products:
        # bikin keyword untuk Unsplash
        keyword = name.replace(" ", "-")
        url = f"https://source.unsplash.com/512x512/?{keyword}"

        # update DB
        cur.execute("UPDATE Products SET image_url=? WHERE productid=?", (url, pid))
        print(f"✅ {name} -> {url}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    main()
