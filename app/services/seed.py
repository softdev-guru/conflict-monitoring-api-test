import csv

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.db.models import ConflictData, User


def _to_int_or_none(v: str):
    v = (v or '').strip()
    if v == '':
        return None
    return int(float(v))


def seed_admin(db: Session) -> None:
    existing = db.scalar(select(User).limit(1))
    if existing:
        return

    admin = User(
        email=settings.first_admin_email,
        password_hash=hash_password(settings.first_admin_password),
        is_admin=True,
    )
    db.add(admin)
    db.commit()


def seed_conflict_data(db: Session) -> None:
    existing = db.scalar(select(ConflictData.id).limit(1))
    if existing:
        return

    path = settings.csv_path
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = []
        for r in reader:
            rows.append(
                ConflictData(
                    country=(r.get('country') or '').strip(),
                    admin1=(r.get('admin1') or '').strip(),
                    population=_to_int_or_none(r.get('population', '')),
                    events=int(float((r.get('events') or '0').strip() or 0)),
                    score=float((r.get('score') or '0').strip() or 0),
                )
            )

    db.add_all(rows)
    db.commit()
