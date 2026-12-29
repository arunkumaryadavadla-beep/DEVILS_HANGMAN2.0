
import os

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session, jsonify
)

from flask_login import (
    LoginManager, login_user,
    logout_user, login_required, current_user
)

from werkzeug.security import (
    generate_password_hash, check_password_hash
)

from models import db, Player, GameSave
from words import get_random_word


# ---------------- APPLICATION CONFIG ----------------

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "dev-only-change-this-secret"
)

os.makedirs(app.instance_path, exist_ok=True)

app.config["SQLALCHEMY_DATABASE_URI"] = (
    "sqlite:///" +
    os.path.join(app.instance_path, "devils_hangman.db")
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


# ---------------- LOGIN CONFIG ----------------

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(Player, int(user_id))


# ---------------- HOME PAGE ----------------

@app.route("/")
def index():
    return render_template("index.html")


# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        game_id = request.form.get("game_id", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not game_id or not username or not password:
            flash("All fields are required.", "error")
            return redirect(url_for("register"))

        if len(game_id) < 4 or len(game_id) > 30:
            flash("Game ID must be 4-30 characters.", "error")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
            return redirect(url_for("register"))

        existing_player = Player.query.filter_by(
            game_id=game_id
        ).first()

        if existing_player:
            flash("Game ID already exists.", "error")
            return redirect(url_for("register"))

        player = Player(
            game_id=game_id,
            username=username,
            password_hash=generate_password_hash(password)
        )

        db.session.add(player)
        db.session.commit()

        login_user(player)

        flash("Welcome to the cursed world!", "success")

        return redirect(url_for("dashboard"))

    return render_template("register.html")


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        game_id = request.form.get("game_id", "").strip()
        password = request.form.get("password", "")

        player = Player.query.filter_by(
            game_id=game_id
        ).first()

        if player and check_password_hash(
            player.password_hash, password
        ):

            login_user(player)

            flash("Welcome back, Devil Hunter!", "success")

            return redirect(url_for("dashboard"))

        flash("Invalid Game ID or Password.", "error")

    return render_template("login.html")


# ---------------- LOGOUT ----------------

@app.route("/logout")
@login_required
def logout():

    logout_user()
    session.clear()

    return redirect(url_for("index"))


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
@login_required
def dashboard():

    saved_game = (
        GameSave.query
        .filter_by(
            player_id=current_user.id,
            status="playing"
        )
        .order_by(GameSave.updated_at.desc())
        .first()
    )

    return render_template(
        "dashboard.html",
        player=current_user,
        saved_game=saved_game
    )


# ---------------- CREATE NEW GAME ----------------

@app.route("/new_game", methods=["POST"])
@login_required
def new_game():

    difficulty = request.form.get(
        "difficulty", "easy"
    ).lower()

    allowed_difficulties = [
        "easy",
        "medium",
        "hard",
        "nightmare",
        "hell"
    ]

    if difficulty not in allowed_difficulties:
        difficulty = "easy"

    secret_word = get_random_word(difficulty)

    new_save = GameSave(
        player_id=current_user.id,
        difficulty=difficulty,
        current_word=secret_word,
        guessed_letters="",
        wrong_guesses=0,
        max_attempts=6,
        status="playing"
    )

    db.session.add(new_save)
    db.session.commit()

    flash("A new challenge has begun!", "success")

    return render_template(
        "game.html",
        player=current_user,
        saved_game=new_save
    )


# ---------------- RESUME GAME ----------------

@app.route("/resume")
@login_required
def resume_game():

    saved_game = (
        GameSave.query
        .filter_by(
            player_id=current_user.id,
            status="playing"
        )
        .order_by(GameSave.updated_at.desc())
        .first()
    )

    if not saved_game:

        flash("No saved game found!", "info")

        return redirect(url_for("dashboard"))

    return render_template(
        "game.html",
        player=current_user,
        saved_game=saved_game
    )


# ---------------- ERROR HANDLERS ----------------

@app.errorhandler(404)
def not_found(error):
    return "404 - Page not found", 404


@app.errorhandler(500)
def server_error(error):
    db.session.rollback()
    return "500 - Internal Server Error", 500


# ---------------- DATABASE INITIALIZATION ----------------

with app.app_context():
    db.create_all()


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )
