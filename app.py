from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123" 

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="labexam_db"
    )

@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("chat"))
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]   # plain text (required by instructor)

        db = get_db()
        cur = db.cursor()

        try:
            cur.execute("INSERT INTO users (username, password) VALUES (%s, %s)", 
                        (username, password))
            db.commit()
            return redirect(url_for("login"))
        except:
            return "Username already exists!"

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        cur = db.cursor(dictionary=True)

        cur.execute("SELECT * FROM users WHERE username=%s AND password=%s",
                    (username, password))
        user = cur.fetchone()

        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("chat"))
        else:
            return "Invalid username or password!"

    return render_template("login.html")

@app.route("/chat", methods=["GET", "POST"])
def chat():
    if "user_id" not in session:
        return redirect(url_for("login"))

    db = get_db()
    cur = db.cursor(dictionary=True)

    if request.method == "POST":
        message = request.form["message"]
        user_id = session["user_id"]

        cur.execute("INSERT INTO messages (user_id, message) VALUES (%s, %s)",
                    (user_id, message))
        db.commit()

        return redirect(url_for("chat"))

    cur.execute("""
        SELECT messages.message, messages.timestamp, users.username
        FROM messages
        JOIN users ON messages.user_id = users.id
        ORDER BY messages.timestamp ASC
    """)
    chat_messages = cur.fetchall()

    return render_template("chat.html", messages=chat_messages, username=session["username"])

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
