from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "kinetrexa_portfolio_secret_key"

DATABASE = "database.db"


# -----------------------------
# DATABASE CONNECTION
# -----------------------------
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# -----------------------------
# CREATE DATABASE
# -----------------------------
def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            technologies TEXT NOT NULL,
            github TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL
        )
    """)

    # Add sample projects only if database is empty
    count = conn.execute(
        "SELECT COUNT(*) FROM projects"
    ).fetchone()[0]

    if count == 0:
        sample_projects = [
            (
                "Stress Relieving Method using ML",
                "A machine learning project that detects facial emotions and provides stress-relief recommendations.",
                "Python, TensorFlow, Keras, OpenCV, Streamlit",
                "https://github.com/"
            ),
            (
                "Game Controller using Hand Gestures",
                "A computer vision based game controller using hand gestures.",
                "Python, OpenCV, MediaPipe, PyAutoGUI",
                "https://github.com/"
            ),
            (
                "Data Analytics Dashboard",
                "An interactive dashboard for analyzing and visualizing business data.",
                "Python, Pandas, Power BI, MySQL",
                "https://github.com/"
            )
        ]

        conn.executemany("""
            INSERT INTO projects
            (title, description, technologies, github)
            VALUES (?, ?, ?, ?)
        """, sample_projects)

    conn.commit()
    conn.close()


# -----------------------------
# HOME PAGE
# -----------------------------
@app.route("/")
def index():
    conn = get_db_connection()

    projects = conn.execute(
        "SELECT * FROM projects ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        projects=projects
    )


# -----------------------------
# CONTACT FORM
# -----------------------------
@app.route("/contact", methods=["POST"])
def contact():

    name = request.form.get("name")
    email = request.form.get("email")
    message = request.form.get("message")

    if not name or not email or not message:
        return "Please fill all fields."

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO contacts
        (name, email, message)
        VALUES (?, ?, ?)
    """, (name, email, message))

    conn.commit()
    conn.close()

    return redirect(url_for("index") + "#contact")


# -----------------------------
# LOGIN PAGE
# -----------------------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        # Demo admin credentials
        if username == "admin" and password == "admin123":

            session["admin"] = True

            return redirect(url_for("admin"))

        return render_template(
            "login.html",
            error="Invalid username or password"
        )

    return render_template("login.html")


# -----------------------------
# ADMIN DASHBOARD
# -----------------------------
@app.route("/admin")
def admin():

    if not session.get("admin"):
        return redirect(url_for("login"))

    conn = get_db_connection()

    projects = conn.execute(
        "SELECT * FROM projects ORDER BY id DESC"
    ).fetchall()

    contacts = conn.execute(
        "SELECT * FROM contacts ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template(
        "admin.html",
        projects=projects,
        contacts=contacts
    )


# -----------------------------
# ADD PROJECT
# -----------------------------
@app.route("/add-project", methods=["POST"])
def add_project():

    if not session.get("admin"):
        return redirect(url_for("login"))

    title = request.form.get("title")
    description = request.form.get("description")
    technologies = request.form.get("technologies")
    github = request.form.get("github")

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO projects
        (title, description, technologies, github)
        VALUES (?, ?, ?, ?)
    """, (
        title,
        description,
        technologies,
        github
    ))

    conn.commit()
    conn.close()

    return redirect(url_for("admin"))


# -----------------------------
# DELETE PROJECT
# -----------------------------
@app.route("/delete-project/<int:project_id>")
def delete_project(project_id):

    if not session.get("admin"):
        return redirect(url_for("login"))

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM projects WHERE id = ?",
        (project_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("admin"))


# -----------------------------
# LOGOUT
# -----------------------------
@app.route("/logout")
def logout():

    session.pop("admin", None)

    return redirect(url_for("index"))


# -----------------------------
# API - PROJECTS
# -----------------------------
@app.route("/api/projects")
def api_projects():

    conn = get_db_connection()

    projects = conn.execute(
        "SELECT * FROM projects"
    ).fetchall()

    conn.close()

    projects_list = []

    for project in projects:
        projects_list.append({
            "id": project["id"],
            "title": project["title"],
            "description": project["description"],
            "technologies": project["technologies"],
            "github": project["github"]
        })

    return jsonify(projects_list)


# -----------------------------
# RUN APPLICATION
# -----------------------------
if __name__ == "__main__":

    init_db()

    app.run(
        debug=True
    )