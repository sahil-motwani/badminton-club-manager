"""
Unit tests for badminton scoring rules.
These tests run against pure functions — no DB, no Flask, no fixtures needed.
Every rule enforced in scoring.py has at least one passing and one failing case.
"""

import pytest
from app.utils.scoring import (
    ScoringError,
    GameScore,
    parse_score,
    validate_game_score,
    validate_match_score,
)

P1, P2 = 1, 2  # Dummy player IDs


# ── parse_score ───────────────────────────────────────────────────────────────

class TestParseScore:
    def test_two_game_match(self):
        games = parse_score("21-18,21-15")
        assert games == [GameScore(21, 18), GameScore(21, 15)]

    def test_three_game_match(self):
        games = parse_score("21-18,15-21,21-19")
        assert len(games) == 3

    def test_strips_whitespace(self):
        games = parse_score(" 21-18 , 21-15 ")
        assert games[0] == GameScore(21, 18)

    def test_empty_string_raises(self):
        with pytest.raises(ScoringError, match="empty"):
            parse_score("")

    def test_one_game_raises(self):
        with pytest.raises(ScoringError, match="2 or 3 games"):
            parse_score("21-18")

    def test_four_games_raises(self):
        with pytest.raises(ScoringError, match="2 or 3 games"):
            parse_score("21-18,21-15,21-10,21-5")

    def test_non_integer_raises(self):
        with pytest.raises(ScoringError, match="integers"):
            parse_score("21-abc,21-15")

    def test_missing_dash_raises(self):
        with pytest.raises(ScoringError, match="format"):
            parse_score("2118,21-15")


# ── validate_game_score ───────────────────────────────────────────────────────

class TestValidateGameScore:
    def test_standard_win(self):
        validate_game_score(GameScore(21, 15), 1)  # should not raise

    def test_deuce_win_23_21(self):
        validate_game_score(GameScore(23, 21), 1)  # should not raise

    def test_hard_cap_30_29(self):
        validate_game_score(GameScore(30, 29), 1)  # should not raise

    def test_hard_cap_29_30(self):
        validate_game_score(GameScore(29, 30), 1)  # should not raise

    def test_winner_below_21_raises(self):
        with pytest.raises(ScoringError, match="at least 21"):
            validate_game_score(GameScore(20, 15), 1)

    def test_20_20_without_deuce_resolution_raises(self):
        with pytest.raises(ScoringError, match="20-20"):
            validate_game_score(GameScore(21, 20), 1)

    def test_deuce_single_point_lead_raises(self):
        with pytest.raises(ScoringError, match="exactly 2"):
            validate_game_score(GameScore(24, 23), 1)

    def test_score_above_30_raises(self):
        with pytest.raises(ScoringError, match="exceed 30"):
            validate_game_score(GameScore(31, 29), 1)

    def test_negative_score_raises(self):
        with pytest.raises(ScoringError, match="negative"):
            validate_game_score(GameScore(-1, 21), 1)


# ── validate_match_score (full pipeline) ─────────────────────────────────────

class TestValidateMatchScore:
    def test_p1_wins_2_0(self):
        winner = validate_match_score("21-15,21-18", P1, P2)
        assert winner == P1

    def test_p2_wins_2_0(self):
        winner = validate_match_score("15-21,18-21", P1, P2)
        assert winner == P2

    def test_p1_wins_2_1(self):
        winner = validate_match_score("21-18,15-21,21-19", P1, P2)
        assert winner == P1

    def test_p2_wins_2_1(self):
        winner = validate_match_score("18-21,21-15,19-21", P1, P2)
        assert winner == P2

    def test_deuce_game_in_match(self):
        winner = validate_match_score("22-20,21-18", P1, P2)
        assert winner == P1

    def test_hard_cap_game_in_match(self):
        winner = validate_match_score("30-29,21-18", P1, P2)
        assert winner == P1

    def test_invalid_game_score_propagates(self):
        with pytest.raises(ScoringError):
            validate_match_score("21-20,21-18", P1, P2)

    def test_no_winner_two_games_1_1_raises(self):
        # Two games played but each player won one — impossible to determine winner
        with pytest.raises(ScoringError, match="must win 2 games"):
            validate_match_score("21-15,15-21", P1, P2)

    def test_same_player_id_raises_at_schema_level(self):
        # Scoring layer doesn't enforce this — schemas.py does — but worth noting
        # This test documents the boundary: scoring.py trusts IDs are different
        winner = validate_match_score("21-15,21-18", P1, P1)
        assert winner == P1  # scoring layer returns an ID; schema layer rejects it
