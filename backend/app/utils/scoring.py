"""
Badminton scoring rules — pure functions, no side effects.
All match validation passes through here before any DB write.

Rules enforced (BWF standard, singles):
  - First to 21 points wins a game, must lead by 2
  - At 20-20 (deuce), play continues until one player leads by 2
  - Hard cap at 30 — first to 30 wins regardless of margin
  - Match is best of 3 games
  - Winner must win 2 games
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class GameScore:
    p1: int
    p2: int


class ScoringError(ValueError):
    """Raised when a score violates badminton rules."""


def parse_score(raw: str) -> list[GameScore]:
    """
    Parse a score string like "21-18,15-21,21-19" into GameScore objects.
    Raises ScoringError on malformed input.
    """
    if not raw or not raw.strip():
        raise ScoringError("Score must not be empty")

    games = raw.strip().split(",")
    if len(games) not in (2, 3):
        raise ScoringError(f"A match must have 2 or 3 games, got {len(games)}")

    parsed = []
    for i, game in enumerate(games, 1):
        parts = game.strip().split("-")
        if len(parts) != 2:
            raise ScoringError(f"Game {i}: expected 'P1-P2' format, got '{game}'")
        try:
            p1, p2 = int(parts[0]), int(parts[1])
        except ValueError:
            raise ScoringError(f"Game {i}: scores must be integers")
        parsed.append(GameScore(p1, p2))

    return parsed


def validate_game_score(game: GameScore, game_num: int):
    """Validate a single game's score against BWF rules."""
    p1, p2 = game.p1, game.p2

    if p1 < 0 or p2 < 0:
        raise ScoringError(f"Game {game_num}: scores cannot be negative")

    if p1 > 30 or p2 > 30:
        raise ScoringError(f"Game {game_num}: scores cannot exceed 30 (hard cap)")

    winner_score = max(p1, p2)
    loser_score  = min(p1, p2)

    # Hard cap at 30 — margin of 1 is valid
    if winner_score == 30:
        return

    # Normal win: reach 21, lead by at least 2
    if winner_score < 21:
        raise ScoringError(
            f"Game {game_num}: winning score must be at least 21 (got {winner_score})"
        )

    # At exactly 21 the loser must be at most 19 (no deuce needed)
    # At 22+ (deuce resolved), difference must be exactly 2
    if winner_score == 21 and loser_score > 19:
        raise ScoringError(
            f"Game {game_num}: at 20-20 play continues until a 2-point lead — "
            f"score {p1}-{p2} is invalid"
        )

    if winner_score > 21 and (winner_score - loser_score) != 2:
        raise ScoringError(
            f"Game {game_num}: after deuce the winner must lead by exactly 2 "
            f"(got {p1}-{p2})"
        )


def determine_winner(games: list[GameScore], player1_id: int, player2_id: int) -> int:
    """
    Given parsed game scores, determine which player won the match.
    Raises ScoringError if no player has won 2 games.
    """
    p1_games = sum(1 for g in games if g.p1 > g.p2)
    p2_games = sum(1 for g in games if g.p2 > g.p1)

    if p1_games == 2:
        return player1_id
    if p2_games == 2:
        return player2_id

    raise ScoringError(
        f"Invalid match result: player1 won {p1_games} games, "
        f"player2 won {p2_games} — one player must win 2 games"
    )


def validate_match_score(raw: str, player1_id: int, player2_id: int) -> int:
    """
    Full match validation entry point.
    Returns the winner's player ID, or raises ScoringError.
    """
    games = parse_score(raw)

    for i, game in enumerate(games, 1):
        validate_game_score(game, i)

    return determine_winner(games, player1_id, player2_id)
