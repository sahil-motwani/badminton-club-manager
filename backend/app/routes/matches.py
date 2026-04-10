from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from pydantic import ValidationError

from app import db
from app.models import Match, User
from app.schemas import LogMatchRequest
from app.utils.scoring import ScoringError, validate_match_score

matches_bp = Blueprint("matches", __name__)


@matches_bp.get("/")
@jwt_required()
def list_matches():
    matches = Match.query.order_by(Match.played_at.desc()).all()
    return jsonify([m.to_dict() for m in matches]), 200


@matches_bp.post("/")
@jwt_required()
def log_match():
    try:
        body = LogMatchRequest.model_validate(request.get_json(silent=True) or {})
    except ValidationError as e:
        return jsonify({"error": "Validation failed", "detail": e.errors(include_url=False)}), 400

    # Verify both users exist
    p1 = db.get_or_404(User, body.player1_id)
    p2 = db.get_or_404(User, body.player2_id)

    # Validate score against BWF rules and determine winner
    try:
        winner_id = validate_match_score(body.score, p1.id, p2.id)
    except ScoringError as e:
        return jsonify({"error": "Invalid score", "detail": str(e)}), 422

    match = Match(
        player1_id = p1.id,
        player2_id = p2.id,
        winner_id  = winner_id,
        score      = body.score.strip(),
        notes      = body.notes,
    )
    db.session.add(match)
    db.session.commit()

    return jsonify(match.to_dict()), 201


@matches_bp.get("/<int:match_id>")
@jwt_required()
def get_match(match_id):
    match = db.get_or_404(Match, match_id)
    return jsonify(match.to_dict()), 200