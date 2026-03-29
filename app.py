from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    ''')

    try:
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("arnik", "3025"))
    except:
        pass

    conn.commit()
    conn.close()

init_db()

# ---------- TIMER ----------
def is_unlocked():
    return True   # 🔥 FOR TESTING (change later)

# ---------- ROUTES ----------
@app.route('/')
def home():
    if 'user' in session:
        if is_unlocked():
            return redirect('/surprise')
        else:
            return redirect('/locked')
    return redirect('/login')


@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()

        conn = sqlite3.connect("users.db")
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


@app.route('/locked')
def locked():
    if 'user' not in session:
        return redirect('/login')
    return render_template("locked.html")


# 🔥 AUTO IMAGE LOADER
@app.route('/surprise')
def surprise():
    if 'user' not in session:
        return redirect('/login')

    image_folder = 'static/images'
    images = [f for f in os.listdir(image_folder)
              if f.lower().endswith(('.jpg', '.jpeg', '.png'))]

    return render_template("surprise.html", images=images)


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')



if __name__ == "__main__":
    app.run()