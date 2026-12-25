# ⚽ AI Scout Maghreb

> AI-powered sports talent discovery platform for North Africa 🇹🇳🇩🇿🇲🇦

## 🎯 Overview

AI Scout Maghreb is the first intelligent platform for discovering and evaluating sports talent in North Africa. We use AI-powered scoring algorithms to analyze player performance and connect young athletes with clubs and scouts.

## ✨ Features

- **AI Score Engine** — Position-specific scoring (0-100) analyzing speed, shooting, positioning, fitness, and passing
- **Player Profiles** — Detailed profiles with physical data, match statistics, and AI analysis
- **Multi-country** — Tunisia, Algeria, Morocco, Libya
- **Search & Filters** — Find players by position, country, minimum score, speed
- **Academy Management** — Academies can manage and showcase their players
- **Bilingual** — Arabic RTL interface with French support
- **REST API** — Full API for integration with other platforms

## 🛠 Tech Stack

- **Backend**: Python, FastAPI, SQLAlchemy, SQLite/PostgreSQL
- **Frontend**: Vanilla HTML/CSS/JS (Arabic RTL)
- **AI Engine**: Custom scoring algorithm with position-specific weights
- **Auth**: JWT tokens with bcrypt password hashing

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r backend/requirements.txt

# Run the server
cd backend
uvicorn app.main:app --reload
```

Open http://localhost:8000 in your browser.

**Demo credentials:** ahmed.bensalah@demo.tn / demo1234

## 📊 AI Scoring System

The AI Score is calculated based on 5 key metrics with position-specific weights:

| Position | Speed | Shooting | Positioning | Fitness | Passing |
|----------|-------|----------|-------------|---------|--------|
| Forward | 25% | 25% | 20% | 15% | 15% |
| Midfielder | 15% | 10% | 25% | 20% | 30% |
| Defender | 20% | 5% | 30% | 25% | 20% |
| Goalkeeper | 10% | 0% | 35% | 25% | 30% |

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/register | Register new user |
| POST | /api/auth/login | Login |
| GET | /api/auth/me | Get current user |
| GET | /api/players | List players (with filters) |
| GET | /api/players/:id | Get player detail |
| PUT | /api/players/me | Update my profile |
| GET | /api/academies | List academies |
| GET | /api/stats | Platform statistics |
| GET | /api/health | Health check |

## 🗺 Roadmap

- [ ] Phase 2: Computer Vision video analysis (YOLOv8 + MediaPipe)
- [ ] Phase 3: Multi-sport support (Handball, Athletics, Volleyball)
- [ ] Phase 4: Mobile app (React Native)
- [ ] Phase 5: Advanced analytics dashboard

## 📄 License

MIT

## 👨‍💻 Author

Built with ❤️ in Tunisia
