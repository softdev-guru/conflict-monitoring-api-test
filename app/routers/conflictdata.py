from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.deps import get_current_user, require_admin
from app.db.models import ConflictData, CountryRiskScoreCache, Feedback
from app.db.session import get_db
from app.schemas import (
    ConflictDataRow,
    CountriesDetailResponse,
    CountryAdmin1Detail,
    DeleteConflictDataRequest,
    DeleteResponse,
    FeedbackCreateRequest,
    FeedbackResponse,
    RiskScoreCachedResponse,
    RiskScoreEnqueuedResponse,
)
from app.tasks import compute_country_avg_risk

router = APIRouter(prefix='/conflictdata', tags=['conflictdata'])


@router.get('', response_model=list[ConflictDataRow])
def list_conflict_data(page: int = 1, page_size: int = 20, db: Session = Depends(get_db)):
    if page < 1 or page_size < 1 or page_size > 100:
        raise HTTPException(status_code=400, detail='Invalid pagination')

    offset = (page - 1) * page_size

    rows = db.scalars(
        select(ConflictData)
        .order_by(ConflictData.country.asc(), ConflictData.admin1.asc())
        .offset(offset)
        .limit(page_size)
    ).all()

    return [
        ConflictDataRow(
            id=r.id,
            country=r.country,
            admin1=r.admin1,
            population=r.population,
            events=r.events,
            score=r.score,
        )
        for r in rows
    ]


@router.get('/{country}', response_model=CountriesDetailResponse)
def country_details(country: str, db: Session = Depends(get_db)):
    countries = [c.strip() for c in country.split(',') if c.strip()]
    if not countries:
        raise HTTPException(status_code=400, detail='Country is required')

    rows = db.scalars(select(ConflictData).where(ConflictData.country.in_(countries))).all()
    if not rows:
        raise HTTPException(status_code=404, detail='No data found')

    out: dict[str, list[CountryAdmin1Detail]] = {c: [] for c in countries}
    for r in rows:
        out.setdefault(r.country, []).append(
            CountryAdmin1Detail(admin1=r.admin1, population=r.population, score=r.score)
        )

    return CountriesDetailResponse(countries=out)


@router.get('/{country}/riskscore', response_model=RiskScoreCachedResponse | RiskScoreEnqueuedResponse)
def country_risk_score(country: str, db: Session = Depends(get_db)):
    country = (country or '').strip()
    if not country:
        raise HTTPException(status_code=400, detail='Country is required')

    cache = db.get(CountryRiskScoreCache, country)
    if cache:
        return RiskScoreCachedResponse(country=country, avg_score=cache.avg_score, cached=True)

    task = compute_country_avg_risk.delay(country)
    return RiskScoreEnqueuedResponse(country=country, cached=False, task_id=task.id)


@router.post('/{admin1}/userfeedback', response_model=FeedbackResponse, status_code=201)
def add_feedback(
    admin1: str,
    payload: FeedbackCreateRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    admin1 = (admin1 or '').strip()
    if not admin1:
        raise HTTPException(status_code=400, detail='admin1 is required')

    conflict = db.scalar(
        select(ConflictData).where(
            (ConflictData.country == payload.country) & (ConflictData.admin1 == admin1)
        )
    )
    if not conflict:
        raise HTTPException(status_code=404, detail='Conflict entry not found for country+admin1')

    fb = Feedback(user_id=user.id, conflict_id=conflict.id, text=payload.text)
    db.add(fb)
    db.commit()
    db.refresh(fb)

    return FeedbackResponse(
        id=fb.id,
        user_id=fb.user_id,
        conflict_id=fb.conflict_id,
        text=fb.text,
        created_at=fb.created_at,
    )


@router.delete('', response_model=DeleteResponse)
def delete_conflict_data(
    payload: DeleteConflictDataRequest,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    with db.begin():
        stmt = delete(ConflictData).where(
            (ConflictData.country == payload.country) & (ConflictData.admin1 == payload.admin1)
        )
        res = db.execute(stmt)

    deleted = int(res.rowcount or 0)
    if deleted == 0:
        raise HTTPException(status_code=404, detail='No rows matched country+admin1')

    return DeleteResponse(deleted=deleted)
