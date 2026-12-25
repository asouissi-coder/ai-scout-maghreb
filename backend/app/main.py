from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
from datetime import datetime, date

from app.database import engine, get_db, Base
from app.models import User, PlayerProfile, AcademyProfile
from app.schemas import (
    UserCreate, UserResponse, Token,
    PlayerCreate, PlayerUpdate, PlayerResponse,
    AcademyCreate, AcademyResponse,
)
from app.auth import hash_password, verify_password, create_access_token, require_auth, get_current_user
from app.scoring import calculate_ai_score

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Scout Maghreb API",
    description="Plateforme de decouverte des talents sportifs en Afrique du Nord",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ========== SEED DATA ==========
@app.on_event("startup")
def seed_demo_data():
    db = Session(bind=engine)
    if db.query(User).count() > 0:
        db.close()
        return

    # Create demo academy
    academy_user = User(
        email="academy@esperance.tn",
        hashed_password=hash_password("demo1234"),
        full_name="Academie Esperance Sportive de Tunis",
        role="academy",
        city="Tunis",
        country="Tunisia",
    )
    db.add(academy_user)
    db.flush()

    academy = AcademyProfile(
        user_id=academy_user.id,
        name="Academie Esperance de Tunis",
        city="Tunis",
        country="Tunisia",
        sport="football",
        description="L'une des meilleures academies de formation en Tunisie",
        founded_year=1919,
        player_count=0,
    )
    db.add(academy)
    db.flush()

    # Demo players
    demo_players = [
        {
            "email": "ahmed.bensalah@demo.tn", "name": "Ahmed Ben Salah",
            "city": "Tunis", "position": "forward",
            "dob": "2007-03-15", "height": 178, "weight": 72,
            "speed": 30.5, "sprint": 5.1, "agility": 75, "endurance": 82,
            "goals": 7, "assists": 3, "passes": 45, "interceptions": 5,
            "accuracy": 65, "matches": 10,
        },
        {
            "email": "youssef.trabelsi@demo.tn", "name": "Youssef Trabelsi",
            "city": "Sfax", "position": "midfielder",
            "dob": "2006-08-22", "height": 175, "weight": 68,
            "speed": 28.0, "sprint": 5.4, "agility": 82, "endurance": 88,
            "goals": 2, "assists": 8, "passes": 120, "interceptions": 15,
            "accuracy": 45, "matches": 12,
        },
        {
            "email": "omar.chaabane@demo.tn", "name": "Omar Chaabane",
            "city": "Sousse", "position": "defender",
            "dob": "2007-01-10", "height": 185, "weight": 80,
            "speed": 27.0, "sprint": 5.6, "agility": 70, "endurance": 85,
            "goals": 1, "assists": 2, "passes": 80, "interceptions": 30,
            "accuracy": 30, "matches": 10,
        },
        {
            "email": "mehdi.jaziri@demo.tn", "name": "Mehdi Jaziri",
            "city": "Bizerte", "position": "goalkeeper",
            "dob": "2006-11-05", "height": 190, "weight": 83,
            "speed": 22.0, "sprint": 6.0, "agility": 88, "endurance": 78,
            "goals": 0, "assists": 0, "passes": 60, "interceptions": 0,
            "accuracy": 0, "matches": 10,
        },
        {
            "email": "karim.bouazizi@demo.tn", "name": "Karim Bouazizi",
            "city": "Gabes", "position": "forward",
            "dob": "2008-05-20", "height": 170, "weight": 65,
            "speed": 32.0, "sprint": 4.9, "agility": 80, "endurance": 75,
            "goals": 12, "assists": 4, "passes": 30, "interceptions": 3,
            "accuracy": 72, "matches": 10,
        },
        {
            "email": "amine.gharbi@demo.tn", "name": "Amine Gharbi",
            "city": "Nabeul", "position": "midfielder",
            "dob": "2007-07-12", "height": 173, "weight": 69,
            "speed": 29.0, "sprint": 5.2, "agility": 78, "endurance": 90,
            "goals": 4, "assists": 6, "passes": 95, "interceptions": 12,
            "accuracy": 55, "matches": 10,
        },
        {
            "email": "walid.hamdi@demo.dz", "name": "Walid Hamdi",
            "city": "Alger", "country": "Algeria", "position": "forward",
            "dob": "2006-09-30", "height": 182, "weight": 76,
            "speed": 31.0, "sprint": 5.0, "agility": 72, "endurance": 80,
            "goals": 9, "assists": 5, "passes": 40, "interceptions": 4,
            "accuracy": 68, "matches": 10,
        },
        {
            "email": "rachid.amrani@demo.ma", "name": "Rachid Amrani",
            "city": "Casablanca", "country": "Morocco", "position": "defender",
            "dob": "2007-04-18", "height": 183, "weight": 78,
            "speed": 28.5, "sprint": 5.3, "agility": 76, "endurance": 86,
            "goals": 2, "assists": 1, "passes": 70, "interceptions": 25,
            "accuracy": 40, "matches": 10,
        },
    ]

    for p in demo_players:
        u = User(
            email=p["email"],
            hashed_password=hash_password("demo1234"),
            full_name=p["name"],
            role="player",
            city=p["city"],
            country=p.get("country", "Tunisia"),
        )
        db.add(u)
        db.flush()

        profile = PlayerProfile(
            user_id=u.id,
            sport="football",
            position=p["position"],
            date_of_birth=p["dob"],
            height_cm=p["height"],
            weight_kg=p["weight"],
            preferred_foot="right",
            max_speed_kmh=p["speed"],
            sprint_time_40m=p["sprint"],
            agility_score=p["agility"],
            endurance_score=p["endurance"],
            goals=p["goals"],
            assists=p["assists"],
            successful_passes=p["passes"],
            interceptions=p["interceptions"],
            shot_accuracy=p["accuracy"],
            matches_played=p["matches"],
            academy_id=academy.id if p.get("country", "Tunisia") == "Tunisia" else None,
            is_public=True,
        )
        db.add(profile)
        db.flush()

        # Calculate AI Score
        scores = calculate_ai_score(profile)
        for key, val in scores.items():
            setattr(profile, key, val)

    academy.player_count = 6
    db.commit()
    db.close()


# ========== AUTH ==========
@app.post("/api/auth/register", response_model=Token)
def register(data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(400, "Email already registered")

    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
        role=data.role,
        phone=data.phone,
        city=data.city,
        country=data.country,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    if data.role == "player":
        profile = PlayerProfile(user_id=user.id, sport="football")
        db.add(profile)
        db.commit()

    token = create_access_token({"sub": user.id})
    return Token(access_token=token, token_type="bearer", user=UserResponse.model_validate(user))


@app.post("/api/auth/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(401, "Invalid credentials")

    token = create_access_token({"sub": user.id})
    return Token(access_token=token, token_type="bearer", user=UserResponse.model_validate(user))


@app.get("/api/auth/me", response_model=UserResponse)
def me(user: User = Depends(require_auth)):
    return UserResponse.model_validate(user)


# ========== PLAYERS ==========
def _player_to_response(profile: PlayerProfile) -> PlayerResponse:
    return PlayerResponse(
        id=profile.id,
        user_id=profile.user_id,
        sport=profile.sport or "football",
        position=profile.position,
        date_of_birth=profile.date_of_birth,
        height_cm=profile.height_cm,
        weight_kg=profile.weight_kg,
        preferred_foot=profile.preferred_foot,
        max_speed_kmh=profile.max_speed_kmh,
        goals=profile.goals or 0,
        assists=profile.assists or 0,
        shot_accuracy=profile.shot_accuracy or 0,
        matches_played=profile.matches_played or 0,
        ai_score=profile.ai_score or 0,
        speed_score=profile.speed_score or 0,
        shooting_score=profile.shooting_score or 0,
        positioning_score=profile.positioning_score or 0,
        fitness_score=profile.fitness_score or 0,
        passing_score=profile.passing_score or 0,
        bio=profile.bio,
        is_public=profile.is_public,
        full_name=profile.user.full_name if profile.user else None,
        city=profile.user.city if profile.user else None,
        country=profile.user.country if profile.user else None,
        academy_name=profile.academy.name if profile.academy else None,
    )


@app.get("/api/players", response_model=list[PlayerResponse])
def list_players(
    sport: Optional[str] = None,
    position: Optional[str] = None,
    country: Optional[str] = None,
    city: Optional[str] = None,
    min_score: Optional[float] = None,
    min_speed: Optional[float] = None,
    sort_by: str = "ai_score",
    limit: int = Query(default=50, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(PlayerProfile).join(User).filter(PlayerProfile.is_public == True)

    if sport:
        q = q.filter(PlayerProfile.sport == sport)
    if position:
        q = q.filter(PlayerProfile.position == position)
    if country:
        q = q.filter(User.country == country)
    if city:
        q = q.filter(User.city == city)
    if min_score:
        q = q.filter(PlayerProfile.ai_score >= min_score)
    if min_speed:
        q = q.filter(PlayerProfile.max_speed_kmh >= min_speed)

    if sort_by == "speed":
        q = q.order_by(PlayerProfile.max_speed_kmh.desc())
    elif sort_by == "goals":
        q = q.order_by(PlayerProfile.goals.desc())
    else:
        q = q.order_by(PlayerProfile.ai_score.desc())

    players = q.limit(limit).all()
    return [_player_to_response(p) for p in players]


@app.get("/api/players/{player_id}", response_model=PlayerResponse)
def get_player(player_id: int, db: Session = Depends(get_db)):
    profile = db.query(PlayerProfile).filter(PlayerProfile.id == player_id).first()
    if not profile:
        raise HTTPException(404, "Player not found")
    return _player_to_response(profile)


@app.put("/api/players/me", response_model=PlayerResponse)
def update_my_profile(data: PlayerUpdate, user: User = Depends(require_auth), db: Session = Depends(get_db)):
    profile = db.query(PlayerProfile).filter(PlayerProfile.user_id == user.id).first()
    if not profile:
        raise HTTPException(404, "Player profile not found")

    for key, val in data.model_dump(exclude_unset=True).items():
        setattr(profile, key, val)

    # Recalculate AI Score
    scores = calculate_ai_score(profile)
    for key, val in scores.items():
        setattr(profile, key, val)

    db.commit()
    db.refresh(profile)
    return _player_to_response(profile)


# ========== ACADEMIES ==========
@app.get("/api/academies", response_model=list[AcademyResponse])
def list_academies(db: Session = Depends(get_db)):
    academies = db.query(AcademyProfile).all()
    return [AcademyResponse.model_validate(a) for a in academies]


@app.get("/api/academies/{academy_id}", response_model=AcademyResponse)
def get_academy(academy_id: int, db: Session = Depends(get_db)):
    a = db.query(AcademyProfile).filter(AcademyProfile.id == academy_id).first()
    if not a:
        raise HTTPException(404, "Academy not found")
    return AcademyResponse.model_validate(a)


@app.get("/api/academies/{academy_id}/players", response_model=list[PlayerResponse])
def get_academy_players(academy_id: int, db: Session = Depends(get_db)):
    players = (
        db.query(PlayerProfile)
        .filter(PlayerProfile.academy_id == academy_id)
        .order_by(PlayerProfile.ai_score.desc())
        .all()
    )
    return [_player_to_response(p) for p in players]


# ========== STATS ==========
@app.get("/api/stats")
def get_stats(db: Session = Depends(get_db)):
    total_players = db.query(PlayerProfile).count()
    total_academies = db.query(AcademyProfile).count()
    top_player = (
        db.query(PlayerProfile)
        .order_by(PlayerProfile.ai_score.desc())
        .first()
    )
    countries = db.query(User.country).filter(User.role == "player").distinct().count()

    return {
        "total_players": total_players,
        "total_academies": total_academies,
        "countries": countries,
        "top_score": round(top_player.ai_score, 1) if top_player else 0,
    }


@app.get("/api/health")
def health():
    return {"status": "ok", "app": "AI Scout Maghreb", "version": "1.0.0"}


# Serve frontend
from app.serve_frontend import setup_frontend
setup_frontend(app)
