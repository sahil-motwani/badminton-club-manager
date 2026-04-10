# Badminton Club Manager

A small, well-structured club management app for tracking players, logging
matches, and viewing player statistics. Built as a software engineering
assessment submission.

---

## Quick start

**Requirements:** Python 3.11+, Node.js 18+

```bash
# Backend
cd backend
python -m venv venv && source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python run.py                  # API runs at http://localhost:5000

# Frontend (separate terminal)
cd frontend
npm install
npm run dev                    # UI runs at http://localhost:5173

# Tests
cd backend && pytest tests/ -v
```

---

## What it does

- Register / login with JWT authentication
- Add players to the club
- Log singles matches with score validation enforcing BWF rules
- View a player profile dashboard: win rate, match trend, points per match,
  full match history

---

## Architecture

```
browser → React (Vite) → Flask API → SQLite
```

Three bounded modules:

**Players** — identity and profile. Owns: name, email, join date.

**Matches** — the record of what happened. Owns: who played, the score,
when it was played.

**Stats** — always computed from match records, never stored. This is the
most important architectural decision in the system (see below).

---

## Key technical decisions

### 1. Stats are computed, never stored

Win rate, wins, losses, and total matches are calculated by querying the
matches table on every request. There is no `stats` table and no stat columns
on the `players` table.

**Why:** Stored stats create two sources of truth. If a match is deleted or
corrected, a stored stat becomes wrong and there is no automatic way to detect
it. Computed stats are always consistent with the underlying records — they
cannot drift.

**Trade-off:** For a club with thousands of players and tens of thousands of
matches, this query becomes expensive. The right extension at that point is a
materialised view or a background-refreshed cache — not a directly-mutated
counter. That trade-off is documented here and in `claude.md` rather than
pre-optimised.

### 2. Scoring logic is isolated in a pure module

`app/utils/scoring.py` contains all BWF badminton rules as pure functions
with no Flask or SQLAlchemy imports. It can be tested without standing up a
server or a database.

**Why:** Business rules that are tightly coupled to framework code are hard
to test and easy to accidentally bypass. A pure module with a single entry
point (`validate_match_score`) means there is exactly one place where a score
can be accepted or rejected, and every test of that logic is a fast unit test
with no setup cost.

### 3. Every API boundary is validated by Pydantic

All request payloads pass through a schema in `app/schemas.py` before any
route logic runs. Invalid data raises a `ValidationError` that is caught at
the route level and returned as a structured JSON error — it never reaches the
database.

**Why:** Without explicit schemas, validation logic tends to spread across
route handlers, models, and sometimes tests. Centralising it means every
endpoint has a documented contract, and adding a new field means updating one
place.

### 4. Password hashing without a third-party library

Passwords are hashed with PBKDF2-HMAC-SHA256, 260,000 iterations, 32-byte
random salt, implemented in the `User` model using Python's standard library
only.

**Why:** `bcrypt` and `argon2` are good choices but add dependencies.
PBKDF2 at 260,000 iterations meets OWASP recommendations and the implementation
is fully auditable in ~10 lines. In a production system I would use `argon2-cffi`.

### 5. JWT stored in sessionStorage, not localStorage

The frontend stores the JWT token in `sessionStorage`. It is attached to
every API request via an Axios interceptor.

**Why:** `localStorage` persists across browser sessions and is accessible
to any JavaScript on the page, making it a target for XSS attacks.
`sessionStorage` is cleared when the tab is closed. An HttpOnly cookie would
be more secure still — that is the natural next step (noted as an extension
below).

### 6. Same error for wrong email and wrong password

The login endpoint returns `"Invalid email or password"` for both an unknown
email and a wrong password. It never reveals which one was incorrect.

**Why:** Returning different errors for each case allows an attacker to
enumerate which email addresses have accounts. The cost is a slightly less
helpful error message for legitimate users — an acceptable trade-off.

---

## What is intentionally out of scope

These were deliberate cuts, not oversights:

| Feature | Reason excluded |
|---|---|
| Doubles matches | Requires a different scoring model and player relationship. Clean extension point in `scoring.py`. |
| Refresh tokens | Adds complexity. Natural next step after HttpOnly cookies. |
| Role-based access | No admin/member distinction needed for a single-club tool at this scale. |
| Tournament brackets | A separate bounded context — would warrant its own module. |
| Real-time updates | No concurrent score entry in scope; WebSockets would be the right approach. |
| Pagination | Match history and player lists are small at club scale. Easy to add. |

---

## Risks and weaknesses

**Stats query performance** — `Player.all_matches()` loads all matches for a
player into memory to compute stats. At scale this should be replaced with a
SQL aggregation query (`COUNT`, `SUM` with `GROUP BY`).

**No rate limiting** — The auth endpoints (`/register`, `/login`) have no
rate limiting. A production deployment would add this at the reverse proxy
(nginx) or with `flask-limiter`.

**SQLite in production** — SQLite is fine for development and a single-server
deployment with low concurrency. The `DATABASE_URL` env var makes it trivial
to swap for PostgreSQL.

**Token revocation** — JWTs cannot be invalidated before expiry. A logout
only clears the client-side token. A blocklist in Redis would solve this for
production.

**No HTTPS** — The dev setup uses plain HTTP. Production requires TLS
termination at the reverse proxy.

---

## Extension approach

**Adding a new stat** — Add computation to `Player.stats()` in `models.py`.
No migration or schema change needed unless the stat requires new data.

**Adding doubles support** — Add a `match_type` field to `Match`, create a
`DoublesMatch` variant in `scoring.py` with its own validation rules, and
update the frontend match logging form. The singles path is unchanged.

**Adding tournament brackets** — A new blueprint (`routes/tournaments.py`),
new models (`Tournament`, `Round`), and a new frontend section. The existing
players and matches modules are reused unchanged.

**Scaling stats queries** — Replace `Player.stats()` with a SQLAlchemy query
using `func.count` and `case` expressions. The interface (`player.stats()`)
stays the same — nothing else changes.

---

## AI usage

This project was built with Claude (Anthropic) as a coding assistant.
AI was used for:

- Initial scaffolding of the Flask app factory pattern
- Drafting the Pydantic schema classes
- Writing the test suite structure and fixtures
- Generating the React component boilerplate

All generated code was reviewed for correctness before use. Specific
decisions reviewed and verified manually:

- The PBKDF2 salt split logic (a byte/hex encoding bug was caught and fixed)
- The Pydantic `e.errors()` serialization issue in validation error responses
- The `scoring.py` deuce and hard-cap edge cases were hand-traced against BWF
  rules before the tests were written

`claude.md` documents the constraints used to guide AI generation throughout
the project.
