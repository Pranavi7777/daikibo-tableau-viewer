import json
import os
from functools import wraps
from pathlib import Path

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
WORKBOOK_PATH = BASE_DIR / "Book1.twbx"
PREVIEW_DIR = BASE_DIR / "images"
INSTANCE_DIR = BASE_DIR / "instance"
USERS_FILE = INSTANCE_DIR / "users.json"


def load_users() -> dict:
    if USERS_FILE.exists():
        try:
            return json.loads(USERS_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def save_users(users: dict) -> None:
    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    USERS_FILE.write_text(json.dumps(users, indent=2), encoding="utf-8")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user" not in session:
            flash("Please log in to access the dashboard.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "change-me-in-production")
    app.config["TABLEAU_VIEW_URL"] = os.getenv("TABLEAU_VIEW_URL", "").strip()

    @app.route("/")
    @login_required
    def dashboard():
        previews = []
        if PREVIEW_DIR.exists():
            for p in sorted(PREVIEW_DIR.iterdir()):
                if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
                    previews.append(p.name)

        return render_template(
            "dashboard.html",
            tableau_url=app.config["TABLEAU_VIEW_URL"],
            workbook_exists=WORKBOOK_PATH.exists(),
            workbook_name=WORKBOOK_PATH.name,
            previews=previews,
            current_user=session.get("user"),
        )

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if session.get("user"):
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            users = load_users()

            if not username or not password:
                flash("Username and password are required.", "error")
                return render_template("login.html")

            stored_hash = users.get(username)
            if not stored_hash or not check_password_hash(stored_hash, password):
                flash("Invalid username or password.", "error")
                return render_template("login.html")

            session["user"] = username
            flash("Logged in successfully.", "success")
            return redirect(url_for("dashboard"))

        return render_template("login.html")

    @app.route("/register", methods=["GET", "POST"])
    @app.route("/signup", methods=["GET", "POST"])
    def register():
        if session.get("user"):
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")
            users = load_users()

            if not username or not password:
                flash("Username and password are required.", "error")
                return render_template("register.html")

            if password != confirm_password:
                flash("Passwords do not match.", "error")
                return render_template("register.html")

            if username in users:
                flash("Username already exists. Choose another.", "error")
                return render_template("register.html")

            users[username] = generate_password_hash(password)
            save_users(users)
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login"))

        return render_template("register.html")

    @app.route("/logout", methods=["GET", "POST"])
    def logout():
        if "user" in session:
            session.pop("user", None)
            flash("You have been logged out.", "success")
        return redirect(url_for("login"))

    @app.route("/workbook/download")
    @login_required
    def download_workbook():
        if not WORKBOOK_PATH.exists():
            abort(404, description="Workbook file not found.")

        return send_from_directory(
            directory=WORKBOOK_PATH.parent,
            path=WORKBOOK_PATH.name,
            as_attachment=True,
        )

    @app.route("/preview/<path:filename>")
    @login_required
    def preview_image(filename: str):
        return send_from_directory(PREVIEW_DIR, filename)

    return app
