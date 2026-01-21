import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash
import datetime
import os

app = Flask(__name__)
app.secret_key = "inventory_secret_key"

# 1. DATABASE CONFIGURATION (SQLite version)
DB_FILE = 'inventory.db'

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row 
    return conn

# 2. DATABASE INITIALIZATION
def init_db():
    db = get_db()
    db.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            batch_no TEXT,
            price REAL,
            quantity INTEGER
        )
    ''')
    db.commit()
    db.close()

# Initialize the database file
init_db()

# 3. MAIN DASHBOARD
@app.route('/')
def index():
    try:
        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT * FROM products")
        products = cur.fetchall()
        recs = [p['name'] for p in products if p['quantity'] < 5]
        db.close()
        return render_template('index.html', products=products, recs=recs)
    except Exception as e:
        return f"<h1>Database Error</h1><p>{e}</p>"

# 4. ADD PRODUCT
@app.route('/add', methods=['POST'])
def add_product():
    try:
        db = get_db()
        db.execute("INSERT INTO products (name, batch_no, price, quantity) VALUES (?, ?, ?, ?)", 
                   (request.form['name'], request.form['batch'], request.form['price'], request.form['quantity']))
        db.commit()
        db.close()
    except Exception as e:
        print(f"Error adding product: {e}")
    return redirect(url_for('index'))

# 5. EDIT & UPDATE
@app.route('/edit/<int:id>')
def edit_product(id):
    db = get_db()
    product = db.execute("SELECT * FROM products WHERE id=?", (id,)).fetchone()
    db.close()
    return render_template('edit.html', product=product)

@app.route('/update', methods=['POST'])
def update_product():
    db = get_db()
    db.execute("UPDATE products SET name=?, batch_no=?, price=?, quantity=? WHERE id=?", 
               (request.form['name'], request.form['batch'], request.form['price'], 
                request.form['quantity'], request.form['id']))
    db.commit()
    db.close()
    return redirect(url_for('index'))

# 6. VOID PRODUCT
@app.route('/void/<int:id>')
def void_product(id):
    db = get_db()
    db.execute("DELETE FROM products WHERE id=?", (id,))
    db.commit()
    db.close()
    return redirect(url_for('index'))

# 7. BILLING SYSTEM (Completed)
@app.route('/generate_bill', methods=['POST'])
def generate_bill():
    customer = request.form['customer']
    prod_id = request.form['prod_id']
    buy_qty = int(request.form['buy_qty'])
    
    db = get_db()
    product = db.execute("SELECT name, price, quantity FROM products WHERE id=?", (prod_id,)).fetchone()
    
    if product and product['quantity'] >= buy_qty:
        unit_price = float(product['price'])
        total = unit_price * buy_qty
        tax = total * 0.05
        grand_total = total + tax
        
        # Deduct stock
        db.execute("UPDATE products SET quantity = quantity - ? WHERE id=?", (buy_qty, prod_id))
        db.commit()
        db.close()
        
        return render_template('bill.html', 
                               customer=customer, 
                               product_name=product['name'], 
                               qty=buy_qty, 
                               total=total, 
                               tax=tax, 
                               grand_total=grand_total, 
                               date=datetime.date.today())
    
    db.close()
    return redirect(url_for('index'))

# 8. FINAL RUN CONFIGURATION (Crucial for output!)
if __name__ == '__main__':
    # host='0.0.0.0' allows access from your phone hotspot
    app.run(host='0.0.0.0', port=5000, debug=True)