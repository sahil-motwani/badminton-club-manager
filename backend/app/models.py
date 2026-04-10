from app import db
from datetime import datetime, timezone
import hashlib
import os


class User(db.Model):
    __tablename__ = "users"

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at    = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships — used for match history queries
    matches_as_p1 = db.relationship("Match", foreign_keys="Match.player1_id", backref="player1", lazy="dynamic")
    matches_as_p2 = db.relationship("Match", foreign_keys="Match.player2_id", backref="player2", lazy="dynamic")

    def set_password(self, password: str):
        salt = os.urandom(32)
        key  = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 260_000)
        self.password_hash = salt.hex() + key.hex()

    def check_password(self, password: str) -> bool:
        salt   = bytes.fromhex(self.password_hash[:64])
        stored = bytes.fromhex(self.password_hash[64:])
        key    = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 260_000)
        return key == stored

    def all_matches(self):
        """Return all matches this user was involved in, newest first."""
        from sqlalchemy import or_
        return (
            Match.query
            .filter(or_(Match.player1_id == self.id, Match.player2_id == self.id))
            .order_by(Match.played_at.desc())
            .all()
        )

    def stats(self) -> dict:
        """
        Compute stats entirely from match records.
        Never stored — always derived. Guarantees correctness.
        """
        matches = self.all_matches()
        total   = len(matches)
        wins    = sum(1 for m in matches if m.winner_id == self.id)
        return {
            "total_matches": total,
            "wins":          wins,
            "losses":        total - wins,
            "win_rate":      round(wins / total * 100, 1) if total else 0.0,
        }

    def to_dict(self):
        return {
            "id":         self.id,
            "username":   self.username,
            "email":      self.email,
            "joined_at":  self.created_at.isoformat(),
        }


class Match(db.Model):
    __tablename__ = "matches"

    id          = db.Column(db.Integer, primary_key=True)
    player1_id  = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    player2_id  = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    winner_id   = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    # Score stored as "21-18,21-15" — each game separated by comma
    score       = db.Column(db.String(50), nullable=False)
    played_at   = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    notes       = db.Column(db.String(300), nullable=True)

    def to_dict(self):
        return {
            "id":          self.id,
            "player1_id":  self.player1_id,
            "player1":     self.player1.username if self.player1 else None,
            "player2_id":  self.player2_id,
            "player2":     self.player2.username if self.player2 else None,
            "winner_id":   self.winner_id,
            "score":       self.score,
            "played_at":   self.played_at.isoformat(),
            "notes":       self.notes,
        }