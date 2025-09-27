from flask import Flask, render_template, request, redirect, url_for, send_file
import sqlite3, io, random, qrcode
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = Flask(__name__)
DB_NAME = "restoran.db"

def connect_db():
    return sqlite3.connect(DB_NAME)

# ========== ROUTE UTAMA ==========
@app.route("/")
def index():
    return render_template("index.html")

# ========== PRODUK ==========
@app.route("/produk")
def produk():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM Products")
    products = cur.fetchall()
    conn.close()
    return render_template("produk.html", products=products)

@app.route("/produk/tambah", methods=["POST"])
def tambah_produk():
    nama = request.form["nama"]
    harga = request.form["harga"]
    stok = request.form["stok"]
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO Products (name, price, stock) VALUES (?, ?, ?)",
                (nama, float(harga), int(stok)))
    conn.commit()
    conn.close()
    return redirect(url_for("produk"))

# ========== TRANSAKSI ==========
@app.route("/transaksi", methods=["GET", "POST"])
def transaksi():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM Products")
    products = cur.fetchall()

    if request.method == "POST":
        nama = request.form["nama"]
        telp = request.form["telp"]
        email = request.form["email"]

        cur.execute("INSERT INTO Customer (name, phone, email) VALUES (?, ?, ?)",
                    (nama, telp, email))
        cust_id = cur.lastrowid

        cur.execute("INSERT INTO Orders (customerid, orderdate, status) VALUES (?, ?, ?)",
                    (cust_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "Pending"))
        order_id = cur.lastrowid

        for p in products:
            qty = int(request.form.get(f"qty_{p[0]}", 0))
            if qty > 0:
                subtotal = qty * p[2]
                cur.execute("INSERT INTO OrderItems (orderid, productid, quantity, subtotal) VALUES (?, ?, ?, ?)",
                            (order_id, p[0], qty, subtotal))
                cur.execute("UPDATE Products SET stock = stock - ? WHERE productid = ?", (qty, p[0]))

        conn.commit()
        conn.close()
        return redirect(url_for("billing", order_id=order_id))

    conn.close()
    return render_template("transaksi.html", products=products)

# ========== BILLING ==========
@app.route("/billing/<int:order_id>")
def billing(order_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT o.orderid, c.name, c.phone, c.email, o.orderdate
        FROM Orders o JOIN Customer c ON o.customerid = c.customerid
        WHERE o.orderid=?
    """, (order_id,))
    order = cur.fetchone()

    cur.execute("""
        SELECT p.name, i.quantity, p.price, i.subtotal
        FROM OrderItems i JOIN Products p ON i.productid = p.productid
        WHERE i.orderid=?
    """, (order_id,))
    items = cur.fetchall()
    conn.close()

    total = sum([it[3] for it in items])

    return render_template("billing.html", order=order, items=items, total=total)

# ========== EXPORT PDF ==========
@app.route("/billing/<int:order_id>/pdf")
def billing_pdf(order_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT o.orderid, c.name, c.phone, c.email, o.orderdate
        FROM Orders o JOIN Customer c ON o.customerid = c.customerid
        WHERE o.orderid=?
    """, (order_id,))
    order = cur.fetchone()

    cur.execute("""
        SELECT p.name, i.quantity, p.price, i.subtotal
        FROM OrderItems i JOIN Products p ON i.productid = p.productid
        WHERE i.orderid=?
    """, (order_id,))
    items = cur.fetchall()
    conn.close()

    total = sum([it[3] for it in items])

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 50
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "Dapur Bahagia - Struk Pesanan")
    y -= 30

    c.setFont("Helvetica", 10)
    c.drawString(50, y, f"Order ID: {order[0]}   Tanggal: {order[4]}")
    y -= 15
    c.drawString(50, y, f"Pelanggan: {order[1]} | Telp: {order[2]}")
    y -= 15
    c.drawString(50, y, f"Email: {order[3]}")
    y -= 25

    c.line(50, y, width - 50, y)
    y -= 20

    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "Produk")
    c.drawString(250, y, "Qty")
    c.drawString(300, y, "Harga")
    c.drawString(400, y, "Subtotal")
    y -= 15
    c.setFont("Helvetica", 10)

    for item in items:
        nama, qty, harga, subtotal = item
        c.drawString(50, y, str(nama))
        c.drawString(250, y, str(qty))
        c.drawString(300, y, f"Rp{harga:,.0f}")
        c.drawString(400, y, f"Rp{subtotal:,.0f}")
        y -= 15

    y -= 10
    c.line(50, y, width - 50, y)
    y -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(300, y, "Total:")
    c.drawString(400, y, f"Rp{total:,.0f}")
    y -= 40

    c.setFont("Helvetica", 10)
    c.drawString(50, y, "Metode Pembayaran: Tunai / Non Tunai")
    y -= 40
    c.drawString(50, y, "Terima kasih telah berbelanja 🙏")

    c.showPage()
    c.save()

    buffer.seek(0)
    return send_file(buffer, as_attachment=True,
                     download_name=f"billing_{order_id}.pdf",
                     mimetype="application/pdf")

# ========== QR CODE ==========
@app.route("/qrcode/<int:order_id>")
def qr_code(order_id):
    data = f"ORDER:{order_id}|PAY"
    img = qrcode.make(data)
    buf = io.BytesIO()
    img.save(buf, "PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png")

if __name__ == "__main__":
    app.run(debug=True)
