from datetime import datetime, timezone

from sqlalchemy import func, select

from app.celery_app import celery_app
from app.db.session import SessionLocal
from app.db.models import ConflictData, CountryRiskScoreCache


@celery_app.task(name='tasks.compute_country_avg_risk')
def compute_country_avg_risk(country: str) -> dict:
    country = (country or '').strip()
    if not country:
        return {"error": "country is required"}

    db = SessionLocal()
    try:
        avg_score = db.scalar(select(func.avg(ConflictData.score)).where(ConflictData.country == country))
        if avg_score is None:
            return {"error": "country not found"}

        cache = db.get(CountryRiskScoreCache, country)
        if cache:
            cache.avg_score = float(avg_score)
            cache.computed_at = datetime.now(timezone.utc)
        else:
            db.add(CountryRiskScoreCache(country=country, avg_score=float(avg_score)))

        db.commit()
        return {"country": country, "avg_score": float(avg_score)}
    finally:
        db.close()
