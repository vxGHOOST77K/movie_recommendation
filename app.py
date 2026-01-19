from flask import Flask, render_template, request, redirect, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from recommender import movies, recommend_movies
import webbrowser
from threading import Timer
import os

app = Flask(__name__)
app.secret_key = "movie_secret"

DB_NAME = "database.db"


# -------------------- Browser Auto Open --------------------
def open_browser():
    webbrowser.open_new("http://127.0.0.1:5000")


# -------------------- Database Handling --------------------
def init_db():
    if os.path.exists(DB_NAME):
        try:
            conn = sqlite3.connect(DB_NAME)
            conn.execute("SELECT 1")
            conn.close()
        except:
            os.remove(DB_NAME)

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def get_db():
    return sqlite3.connect(DB_NAME)


# -------------------- Routes --------------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT password FROM users WHERE username=?", (username,))
        row = cur.fetchone()
        db.close()

        if row and check_password_hash(row[0], password):
            session["user"] = username
            return redirect("/movies")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        try:
            db = get_db()
            db.execute("INSERT INTO users VALUES (?, ?)", (username, password))
            db.commit()
            db.close()
            return redirect("/")
        except sqlite3.IntegrityError:
            return "Username already exists"

    return render_template("register.html")


@app.route("/movies", methods=["GET", "POST"])
def movie_page():
    results = []
    search_query = ""

    if request.method == "POST":
        search_query = request.form.get("search", "").lower()

        if search_query:
            match = movies[movies["title"].str.lower().str.contains(search_query)]

            if not match.empty:
                movie_id = int(match.iloc[0]["movieId"])
                results = recommend_movies(movie_id).to_dict(orient="records")

    return render_template(
        "movies.html",
        results=results,
        search_query=search_query
    )


# -------------------- App Start --------------------
if __name__ == "__main__":
    init_db()
    Timer(1, open_browser).start()
    app.run(debug=True, use_reloader=False)
