from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ---------- DATABASE PATH (FIXED FOR RENDER) ----------
BASE_DIR = os.getcwd()
DB_PATH = os.path.join(BASE_DIR, "users.db")

# ---------- INIT DATABASE ----------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    ''')

    # default user
    try:
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("arnik", "3025"))
    except:
        pass

    conn.commit()
    conn.close()

# ✅ IMPORTANT
init_db()

# ---------- TIMER ----------
def is_unlocked():
    unlock_time = datetime(2026, 3, 30, 0, 0)
    return datetime.now() >= unlock_time


# ---------- ROUTES ----------

@app.route('/')
def home():
    if 'user' in session:
        if is_unlocked():
            return redirect('/surprise')
        else:
            return redirect('/locked')
    return redirect('/login')


# ---------- LOGIN ----------
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session['user'] = username
            return redirect('/')
        else:
            return render_template("login.html", error="Invalid credentials 💔")

    return render_template("login.html")


# ---------- LOCKED ----------
@app.route('/locked')
def locked():
    if 'user' not in session:
        return redirect('/login')
    return render_template("locked.html")


# ---------- SURPRISE ----------
@app.route('/surprise')
def surprise():
    if 'user' not in session:
        return redirect('/login')

    # 🔥 AUTO LOAD IMAGES
    image_folder = os.path.join(BASE_DIR, 'static/images')

    try:
        images = [f for f in os.listdir(image_folder)
                  if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    except:
        images = []

    return render_template("surprise.html", images=images)


# ---------- LOGOUT ----------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# ---------- ERROR DEBUG (OPTIONAL) ----------
import traceback
@app.errorhandler(500)
def internal_error(e):
    return f"<pre>{traceback.format_exc()}</pre>"


# ---------- RUN ----------
if __name__ == "__main__":
    app.run()