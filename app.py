from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)

# 🔐 Secret Key (REQUIRED for login session)
app.secret_key = "secret123"

# Create DB
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        rating INTEGER,
        comments TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# Home Page
@app.route("/")
def home():
    return render_template("index.html")

# 🔐 LOGIN ROUTE
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Simple login (you can change later)
        if username == "admin" and password == "1234":
            session["admin"] = True
            return redirect("/admin-dashboard")
        else:
            return "Invalid Username or Password"

    return render_template("login.html")

# 🚪 LOGOUT
@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/login")

# Save Feedback
@app.route("/submit-feedback", methods=["POST"])
def submit_feedback():
    name = request.form["name"]
    email = request.form["email"]
    rating = request.form["rating"]
    comments = request.form["comments"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO feedback (name, email, rating, comments) VALUES (?, ?, ?, ?)",
        (name, email, rating, comments)
    )

    conn.commit()
    conn.close()

    return redirect("/")

# 🔒 PROTECTED ADMIN DASHBOARD
@app.route("/admin-dashboard")
def admin_dashboard():
    # Check login
    if "admin" not in session:
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM feedback")
    data = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM feedback")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(rating) FROM feedback")
    avg = cursor.fetchone()[0]

    conn.close()

    return render_template("admin.html", data=data, total=total, avg=avg)


if __name__ == "__main__":
    app.run(debug=True)