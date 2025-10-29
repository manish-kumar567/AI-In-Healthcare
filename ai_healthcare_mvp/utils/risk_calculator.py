def ai_health_risk_score(steps, pain_level, medicine_taken):
    risk_score = 0

    if pain_level > 7:
        risk_score += 40
    elif pain_level > 4:
        risk_score += 20

    if steps < 2000:
        risk_score += 30
    elif steps < 5000:
        risk_score += 10

    if not medicine_taken:
        risk_score += 30

    if risk_score >= 60:
        level = "High"
    elif risk_score >= 30:
        level = "Moderate"
    else:
        level = "Low"

    return {
        "risk_score": risk_score,
        "risk_level": level,
        "ai_recommendation": "Consult doctor urgently" if level == "High" else "Keep monitoring daily"
    }
