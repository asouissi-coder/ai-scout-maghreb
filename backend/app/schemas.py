from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


# --- Auth ---
class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    role: str = "player"
    phone: Optional[str] = None
    city: Optional[str] = None
    country: str = "Tunisia"

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    city: Optional[str] = None
    country: str

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


# --- Player ---
class PlayerCreate(BaseModel):
    sport: str = "football"
    position: Optional[str] = None
    date_of_birth: Optional[str] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    preferred_foot: Optional[str] = None
    max_speed_kmh: Optional[float] = None
    sprint_time_40m: Optional[float] = None
    agility_score: Optional[float] = None
    endurance_score: Optional[float] = None
    goals: int = 0
    assists: int = 0
    successful_passes: int = 0
    interceptions: int = 0
    shot_accuracy: float = 0
    matches_played: int = 0
    bio: Optional[str] = None

class PlayerUpdate(PlayerCreate):
    pass

class PlayerResponse(BaseModel):
    id: int
    user_id: int
    sport: str
    position: Optional[str] = None
    date_of_birth: Optional[str] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    preferred_foot: Optional[str] = None
    max_speed_kmh: Optional[float] = None
    goals: int
    assists: int
    shot_accuracy: float
    matches_played: int
    ai_score: float
    speed_score: float
    shooting_score: float
    positioning_score: float
    fitness_score: float
    passing_score: float
    bio: Optional[str] = None
    is_public: bool
    full_name: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    academy_name: Optional[str] = None

    class Config:
        from_attributes = True


# --- Academy ---
class AcademyCreate(BaseModel):
    name: str
    city: Optional[str] = None
    country: str = "Tunisia"
    sport: str = "football"
    description: Optional[str] = None
    founded_year: Optional[int] = None

class AcademyResponse(BaseModel):
    id: int
    name: str
    city: Optional[str] = None
    country: str
    sport: str
    description: Optional[str] = None
    player_count: int

    class Config:
        from_attributes = True


# --- Search ---
class PlayerSearch(BaseModel):
    sport: Optional[str] = None
    position: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    min_age: Optional[int] = None
    max_age: Optional[int] = None
    min_score: Optional[float] = None
    min_speed: Optional[float] = None
