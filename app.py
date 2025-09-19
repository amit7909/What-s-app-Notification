from flask import Flask, request, render_template
from twilio.twiml.messaging_response import MessagingResponse
import sqlite3
import datetime

app = Flask(__name__)

# Database init
def init_db():
    conn = sqlite3.connect('orders.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS orders
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  phone TEXT,
                  message TEXT,
                  timestamp TEXT)''')
    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    conn = sqlite3.connect('orders.db')
    c = conn.cursor()
    c.execute("SELECT * FROM orders ORDER BY id DESC")
    orders = c.fetchall()
    conn.close()
    return render_template("dashboard.html", orders=orders)

@app.route("/whatsapp", methods=["POST"])
def whatsapp():
    msg = request.form.get('Body')
    sender = request.form.get('From')

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect('orders.db')
    c = conn.cursor()
    c.execute("INSERT INTO orders (phone, message, timestamp) VALUES (?, ?, ?)", (sender, msg, timestamp))
    conn.commit()
    conn.close()

    response = MessagingResponse()
    reply = response.message()

    if "order" in msg.lower() or "medicine" in msg.lower():
        reply.body(f"🛒 Order received! We will check availability.
Delivery charge: ₹20.
Please wait for confirmation.")
    else:
        reply.body("👋 Hi! Send your prescription photo or list the medicines to order.")

    return str(response)

if __name__ == "__main__":
    app.run(debug=True)