from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from app import db
from app.models import Match, User

players_bp = Blueprint("players", __name__)


@players_bp.get("/")
@jwt_required()
def list_players():
    users = User.query.order_by(User.username).all()
    return jsonify([u.to_dict() for u in users]), 200


@players_bp.get("/<int:player_id>")
@jwt_required()
def get_player(player_id):
    user = db.get_or_404(User, player_id)
    return jsonify(user.to_dict()), 200


@players_bp.get("/<int:player_id>/stats")
@jwt_required()
def get_player_stats(player_id):
    user    = db.get_or_404(User, player_id)
    matches = user.all_matches()

    return jsonify({
        **user.to_dict(),
        **user.stats(),
        "match_history": _match_history(user, matches),
    }), 200


# ── helpers ───────────────────────────────────────────────────────────────────

def _match_history(user: User, matches: list[Match]) -> list[dict]:
    """Shape match records from a single user's perspective."""
    history = []
    for m in matches:
        opponent = m.player2 if m.player1_id == user.id else m.player1
        history.append({
            "match_id":    m.id,
            "opponent":    opponent.username,
            "opponent_id": opponent.id,
            "score":       m.score,
            "result":      "win" if m.winner_id == user.id else "loss",
            "played_at":   m.played_at.isoformat(),
        })
    return history