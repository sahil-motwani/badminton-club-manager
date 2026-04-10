# Claude.md — AI Guidance for Badminton Club Manager

This file constrains how AI agents (Claude, Copilot, etc.) should behave when
generating or modifying code in this repository. It exists to protect system
integrity, prevent invalid states, and keep the codebase predictable.

---

## Project overview

A club management app for tracking badminton players, logging matches, and
viewing player statistics. Stack: Python + Flask (API), React (frontend),
SQLite/PostgreSQL (relational DB), JWT authentication.

---

## Architecture rules — never violate these

### 1. Never store derived data
Player stats (wins, losses, win rate, total matches) are always computed from
match records at query time. They are never stored in a column or cached in
any persistent layer.

**Why:** A stored stat can become inconsistent with match records. A computed
stat is always correct by definition.

```python
# CORRECT — compute from source
def stats(self):
    matches = self.all_matches()
    wins = sum(1 for m in matches if m.winner_id == self.id)
    return {"wins": wins, "total": len(matches)}

# WRONG — never do this
player.wins += 1
db.session.commit()
```

### 2. All score validation must go through scoring.py
No route, model, or test may implement its own scoring logic. The single source
of truth for badminton rules is `app/utils/scoring.py`.

```python
# CORRECT
from app.utils.scoring import validate_match_score
winner_id = validate_match_score(score, p1_id, p2_id)

# WRONG — never inline scoring logic in a route
if p1_score >= 21 and p1_score - p2_score >= 2:
    winner = p1
```

### 3. Every API boundary must use a Pydantic schema
No route handler may read raw request data directly. All input must be
validated through a schema in `app/schemas.py` before any business logic runs.

```python
# CORRECT
body = LogMatchRequest.model_validate(request.get_json(silent=True) or {})

# WRONG
data = request.get_json()
player1_id = data["player1_id"]  # unvalidated, unsafe
```

### 4. Never return raw SQLAlchemy model objects
All API responses must go through the model's `.to_dict()` method or an
explicit dict construction. This prevents accidental leaking of internal fields.

```python
# CORRECT
return jsonify(player.to_dict()), 200

# WRONG
return jsonify(player.__dict__), 200
```

### 5. Database session errors must be handled explicitly
Any `db.session.commit()` call that could violate a DB constraint (unique
fields, foreign keys) must be wrapped in a try/except for `IntegrityError`
with a session rollback before returning an error response.

```python
try:
    db.session.add(obj)
    db.session.commit()
except IntegrityError:
    db.session.rollback()
    return jsonify({"error": "Conflict"}), 409
```

---

## Coding standards

### Python
- All functions must have type hints on parameters and return values
- Use dataclasses for value objects (e.g. `GameScore`)
- Raise domain-specific exceptions (`ScoringError`) not generic `ValueError`
- Keep route handlers thin — logic belongs in models or utils, not routes
- No business logic in `__init__.py`

### React / JavaScript
- All API calls go through `src/api/client.js` — no direct `fetch()` calls
- Never store the JWT token in `localStorage` — use `sessionStorage` only
- Components receive data as props or fetch it themselves — no prop drilling
  more than 2 levels deep
- Error states must always be handled and shown to the user — no silent failures

### General
- Prefer explicit over implicit — a clear 20-line function beats a clever 5-liner
- No commented-out code in commits
- Every new route needs at least one test covering the happy path and one
  covering the primary error case

---

## What AI must NOT do in this codebase

- Do not add a `stats` table or any columns that store computed values
- Do not add scoring logic outside of `app/utils/scoring.py`
- Do not bypass Pydantic validation with direct `request.get_json()` access
- Do not add `localStorage` usage anywhere in the frontend
- Do not add role-based auth or multi-tenancy — this is out of scope
- Do not add doubles match support without first updating `scoring.py` rules
- Do not change the password hashing algorithm without a migration strategy
- Do not introduce new dependencies without updating `requirements.txt`
  (backend) or `package.json` (frontend)

---

## Boundary ownership

| Concern               | Owned by                        |
|-----------------------|---------------------------------|
| Badminton rules       | `app/utils/scoring.py` only     |
| Input validation      | `app/schemas.py` only           |
| DB shape              | `app/models.py` only            |
| API contracts         | `app/routes/*.py` + schemas     |
| Auth token lifecycle  | `src/context/AuthContext.jsx`   |
| API communication     | `src/api/client.js` only        |

---

## Safe extension points

When adding new features, follow these patterns:

**New stat on player profile:**
Add computation to `Player.stats()` in `models.py`. No schema or DB changes
needed unless the stat requires a new data source.

**New match field (e.g. tournament name):**
1. Add column to `Match` in `models.py`
2. Add field to `LogMatchRequest` in `schemas.py`
3. Add field to `Match.to_dict()`
4. Update `matches.py` route to pass the new field
5. Add a test for the new field

**New API endpoint:**
1. Add schema to `schemas.py`
2. Add route to the appropriate blueprint
3. Protect with `@jwt_required()`
4. Add tests for happy path and primary error case

---

## Test philosophy

- `tests/test_scoring.py` — pure unit tests, no DB or Flask context needed
- `tests/test_api.py` — integration tests using in-memory SQLite per test
- Each test function gets a fresh DB — no shared state between tests
- Tests document boundaries: if a test says "schema layer rejects X", that is
  intentional and should not be moved to a different layer
