from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect('appointments.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT,
            phone_number TEXT,
            appointment_time TEXT
        )
    ''')

    conn.commit()
    conn.close()

init_db()

# ---------------- MESSAGE FUNCTION ----------------
def send_whatsapp(phone, name, time):
    # SIMULATED WHATSAPP MESSAGE (REAL API yaha lag sakta hai)
    print("\n========== WHATSAPP MESSAGE SENT ==========")
    print(f"To: {phone}")
    print(f"Hello {name}, your appointment is confirmed at {time}")
    print("===========================================\n")


# ---------------- REMINDER FUNCTION ----------------
def check_reminders():
    conn = sqlite3.connect('appointments.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM appointments")
    data = cursor.fetchall()

    now = datetime.now()

    for appt in data:
        try:
            appt_time = datetime.strptime(appt[3], "%Y-%m-%dT%H:%M")
            diff = (appt_time - now).total_seconds()

            if 0 < diff <= 3600:
                print("🔔 REMINDER:")
                print(f"Send reminder to {appt[2]} for {appt[1]}")
        except:
            pass

    conn.close()


# ---------------- ROUTES ----------------
@app.route('/')
def home():
    return render_template('index.html')


@app.route('/add', methods=['POST'])
def add_appointment():

    name = request.form['customer_name']
    phone = request.form['phone_number']
    time = request.form['appointment_time']

    conn = sqlite3.connect('appointments.db')
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO appointments (customer_name, phone_number, appointment_time) VALUES (?, ?, ?)",
        (name, phone, time)
    )

    conn.commit()
    conn.close()

    # send message
    send_whatsapp(phone, name, time)

    return redirect('/dashboard')


@app.route('/dashboard')
def dashboard():

    check_reminders()

    conn = sqlite3.connect('appointments.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM appointments")
    appointments = cursor.fetchall()

    conn.close()

    return render_template('dashboard.html', appointments=appointments)


if __name__ == '__main__':
 app.run(debug=True, port=5002)