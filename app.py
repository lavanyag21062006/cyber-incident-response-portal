from flask import Flask, render_template, request, redirect
from datetime import datetime
import sqlite3

app = Flask(__name__)

# Database Connection
conn = sqlite3.connect("incidents.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    severity TEXT,
    description TEXT,
    date TEXT
)
""")

conn.commit()

# Login Page
@app.route("/")
def login_page():
    return render_template("login.html")


# Login Check
@app.route("/login", methods=["POST"])
def login():

    username = request.form["username"]
    password = request.form["password"]

    if username == "admin" and password == "admin123":
        return redirect("/report")

    return "Invalid Login"


# Report Page
@app.route("/report")
def report():
    return render_template("index.html")


# Submit Incident
@app.route("/submit", methods=["POST"])
def submit():

    title = request.form["title"]
    severity = request.form["severity"]
    description = request.form["description"]

    current_date = datetime.now().strftime("%d-%m-%Y %H:%M")

    cursor.execute(
        """
        INSERT INTO incidents
        (title, severity, description, date)
        VALUES (?, ?, ?, ?)
        """,
        (title, severity, description, current_date)
    )

    conn.commit()

    return redirect("/dashboard")


# Dashboard
@app.route("/dashboard")
def dashboard():

    query = request.args.get("q")

    cursor.execute("""
    SELECT title, severity, description, date
    FROM incidents
    ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    filtered_incidents = []

    for row in rows:
        filtered_incidents.append({
            "title": row[0],
            "severity": row[1],
            "description": row[2],
            "date": row[3]
        })

    if query:
        filtered_incidents = [
            incident for incident in filtered_incidents
            if query.lower() in incident["title"].lower()
        ]

    total_incidents = len(filtered_incidents)

    high_incidents = sum(
        1 for incident in filtered_incidents
        if incident["severity"] == "High"
    )

    medium_incidents = sum(
        1 for incident in filtered_incidents
        if incident["severity"] == "Medium"
    )

    low_incidents = sum(
        1 for incident in filtered_incidents
        if incident["severity"] == "Low"
    )

    return render_template(
        "incidents.html",
        incidents=filtered_incidents,
        total_incidents=total_incidents,
        high_incidents=high_incidents,
        medium_incidents=medium_incidents,
        low_incidents=low_incidents
    )


# Delete Incident
@app.route("/delete/<int:index>")
def delete(index):

    cursor.execute(
        "DELETE FROM incidents WHERE id = ?",
        (index + 1,)
    )

    conn.commit()

    return redirect("/dashboard")


# Logout
@app.route("/logout")
def logout():
    return redirect("/")


# Run Application
if __name__ == "__main__":
    app.run(debug=True)