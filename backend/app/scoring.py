"""
AI Scout Scoring Engine v1.0
Calculates AI Score (0-100) based on player physical and match data.
Weights vary by position.
"""

# Position-specific weights
POSITION_WEIGHTS = {
    "forward": {
        "speed": 0.25,
        "shooting": 0.25,
        "positioning": 0.20,
        "fitness": 0.15,
        "passing": 0.15,
    },
    "midfielder": {
        "speed": 0.15,
        "shooting": 0.10,
        "positioning": 0.25,
        "fitness": 0.20,
        "passing": 0.30,
    },
    "defender": {
        "speed": 0.20,
        "shooting": 0.05,
        "positioning": 0.30,
        "fitness": 0.25,
        "passing": 0.20,
    },
    "goalkeeper": {
        "speed": 0.10,
        "shooting": 0.00,
        "positioning": 0.35,
        "fitness": 0.25,
        "passing": 0.30,
    },
}

DEFAULT_WEIGHTS = {
    "speed": 0.20,
    "shooting": 0.20,
    "positioning": 0.20,
    "fitness": 0.20,
    "passing": 0.20,
}


def _clamp(value: float, low: float = 0, high: float = 100) -> float:
    return max(low, min(high, value))


def calc_speed_score(max_speed_kmh: float | None, sprint_time_40m: float | None) -> float:
    """Score speed from 0-100. Elite youth: ~32-34 km/h, good: 28-32, avg: 24-28."""
    score = 50.0
    if max_speed_kmh:
        if max_speed_kmh >= 34:
            score = 95
        elif max_speed_kmh >= 32:
            score = 85
        elif max_speed_kmh >= 30:
            score = 78
        elif max_speed_kmh >= 28:
            score = 68
        elif max_speed_kmh >= 26:
            score = 55
        elif max_speed_kmh >= 24:
            score = 42
        else:
            score = 30
    if sprint_time_40m:
        sprint_bonus = max(0, (6.0 - sprint_time_40m) * 20)
        score = (score + _clamp(50 + sprint_bonus)) / 2
    return _clamp(score)


def calc_shooting_score(goals: int, matches: int, accuracy: float) -> float:
    """Score shooting from 0-100 based on goals/match ratio and accuracy."""
    if matches == 0:
        return 40.0
    goals_per_match = goals / matches
    gpm_score = min(100, goals_per_match * 100)  # 1 goal/match = 100
    acc_score = accuracy  # already 0-100
    return _clamp(gpm_score * 0.6 + acc_score * 0.4)


def calc_positioning_score(agility: float | None) -> float:
    """MVP: basic positioning from agility. Full version adds video heatmap data."""
    if agility:
        return _clamp(agility)
    return 50.0  # default if no data


def calc_fitness_score(
    endurance: float | None, max_speed: float | None, height: float | None, weight: float | None
) -> float:
    """Fitness from endurance + BMI check."""
    score = 50.0
    if endurance:
        score = _clamp(endurance)
    if height and weight and height > 0:
        bmi = weight / ((height / 100) ** 2)
        if 19 <= bmi <= 24:
            score = min(100, score + 10)
        elif bmi < 17 or bmi > 28:
            score = max(0, score - 15)
    return _clamp(score)


def calc_passing_score(assists: int, successful_passes: int, matches: int) -> float:
    """Score passing from assists and pass success."""
    if matches == 0:
        return 40.0
    assists_per_match = assists / matches
    apm_score = min(100, assists_per_match * 150)  # ~0.67 assists/match = 100
    pass_score = min(100, successful_passes / max(matches, 1) * 2.5)
    return _clamp(apm_score * 0.5 + pass_score * 0.5)


def calculate_ai_score(player) -> dict:
    """
    Calculate the full AI Score breakdown for a player.
    Returns dict with individual scores and total.
    """
    position = player.position or "forward"
    weights = POSITION_WEIGHTS.get(position, DEFAULT_WEIGHTS)

    speed = calc_speed_score(player.max_speed_kmh, player.sprint_time_40m)
    shooting = calc_shooting_score(player.goals, player.matches_played, player.shot_accuracy)
    positioning = calc_positioning_score(player.agility_score)
    fitness = calc_fitness_score(
        player.endurance_score, player.max_speed_kmh, player.height_cm, player.weight_kg
    )
    passing = calc_passing_score(player.assists, player.successful_passes, player.matches_played)

    total = (
        speed * weights["speed"]
        + shooting * weights["shooting"]
        + positioning * weights["positioning"]
        + fitness * weights["fitness"]
        + passing * weights["passing"]
    )

    return {
        "ai_score": round(total, 1),
        "speed_score": round(speed, 1),
        "shooting_score": round(shooting, 1),
        "positioning_score": round(positioning, 1),
        "fitness_score": round(fitness, 1),
        "passing_score": round(passing, 1),
    }
