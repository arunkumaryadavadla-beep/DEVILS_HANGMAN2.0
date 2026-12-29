
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


# PLAYER ACCOUNT
class Player(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)

    game_id = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )

    username = db.Column(
        db.String(50),
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    xp = db.Column(db.Integer, default=0)
    coins = db.Column(db.Integer, default=100)
    level = db.Column(db.Integer, default=1)

    wins = db.Column(db.Integer, default=0)
    losses = db.Column(db.Integer, default=0)
    streak = db.Column(db.Integer, default=0)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    saves = db.relationship(
        "GameSave",
        backref="player",
        cascade="all, delete-orphan"
    )


# SAVED GAME DATA
class GameSave(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    player_id = db.Column(
        db.Integer,
        db.ForeignKey("player.id"),
        nullable=False
    )

    difficulty = db.Column(
        db.String(20),
        default="easy"
    )

    current_word = db.Column(
        db.String(100),
        nullable=False
    )

    guessed_letters = db.Column(
        db.Text,
        default=""
    )

    wrong_guesses = db.Column(
        db.Integer,
        default=0
    )

    max_attempts = db.Column(
        db.Integer,
        default=6
    )

    status = db.Column(
        db.String(20),
        default="playing"
    )

    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )


# PLAYER ACHIEVEMENTS
class Achievement(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    player_id = db.Column(
        db.Integer,
        db.ForeignKey("player.id"),
        nullable=False
    )

    achievement_name = db.Column(
        db.String(100),
        nullable=False
    )

    unlocked_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )
