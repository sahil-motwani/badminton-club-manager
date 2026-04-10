"""
Pydantic schemas — every API boundary is typed and validated here.
Nothing reaches a route handler or the DB without passing through these.
"""

from pydantic import BaseModel, EmailStr, Field, model_validator


# ── Auth ──────────────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    username: str  = Field(min_length=3, max_length=80)
    email:    EmailStr
    password: str  = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email:    EmailStr
    password: str = Field(min_length=1)


# ── Matches ───────────────────────────────────────────────────────────────────

class LogMatchRequest(BaseModel):
    player1_id: int = Field(gt=0)
    player2_id: int = Field(gt=0)
    score:      str = Field(min_length=3, max_length=50)
    notes:      str = Field(default="", max_length=300)

    @model_validator(mode="after")
    def players_must_differ(self):
        if self.player1_id == self.player2_id:
            raise ValueError("A player cannot compete against themselves")
        return self