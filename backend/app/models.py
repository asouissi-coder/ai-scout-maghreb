from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class UserRole(str, enum.Enum):
    PLAYER = "player"
    ACADEMY = "academy"
    SCOUT = "scout"


class Sport(str, enum.Enum):
    FOOTBALL = "football"
    HANDBALL = "handball"
    ATHLETICS = "athletics"
    VOLLEYBALL = "volleyball"


class Position(str, enum.Enum):
    # Football
    GOALKEEPER = "goalkeeper"
    DEFENDER = "defender"
    MIDFIELDER = "midfielder"
    FORWARD = "forward"
    # Handball
    PIVOT = "pivot"
    WING = "wing"
    BACK = "back"
    HB_GOALKEEPER = "hb_goalkeeper"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default=UserRole.PLAYER)
    phone = Column(String(20))
    city = Column(String(100))
    country = Column(String(100), default="Tunisia")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    player_profile = relationship("PlayerProfile", back_populates="user", uselist=False)
    academy_profile = relationship("AcademyProfile", back_populates="user", uselist=False)


class PlayerProfile(Base):
    __tablename__ = "player_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    sport = Column(String(20), default=Sport.FOOTBALL)
    position = Column(String(20))
    date_of_birth = Column(String(10))
    height_cm = Column(Float)
    weight_kg = Column(Float)
    preferred_foot = Column(String(10))
    academy_id = Column(Integer, ForeignKey("academy_profiles.id"), nullable=True)

    # Physical stats
    max_speed_kmh = Column(Float)
    sprint_time_40m = Column(Float)
    agility_score = Column(Float)
    endurance_score = Column(Float)

    # Match stats (last 10 matches)
    goals = Column(Integer, default=0)
    assists = Column(Integer, default=0)
    successful_passes = Column(Integer, default=0)
    interceptions = Column(Integer, default=0)
    shot_accuracy = Column(Float, default=0)
    matches_played = Column(Integer, default=0)

    # AI Score
    ai_score = Column(Float, default=0)
    speed_score = Column(Float, default=0)
    shooting_score = Column(Float, default=0)
    positioning_score = Column(Float, default=0)
    fitness_score = Column(Float, default=0)
    passing_score = Column(Float, default=0)

    bio = Column(Text)
    is_public = Column(Boolean, default=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="player_profile")
    academy = relationship("AcademyProfile", back_populates="players")


class AcademyProfile(Base):
    __tablename__ = "academy_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    name = Column(String(255), nullable=False)
    city = Column(String(100))
    country = Column(String(100), default="Tunisia")
    sport = Column(String(20), default=Sport.FOOTBALL)
    description = Column(Text)
    founded_year = Column(Integer)
    logo_url = Column(String(500))
    website = Column(String(500))
    player_count = Column(Integer, default=0)

    user = relationship("User", back_populates="academy_profile")
    players = relationship("PlayerProfile", back_populates="academy")
