from datetime import date, timedelta

from sqlalchemy import extract, select
from sqlalchemy.orm import Session

from app.models import PracticeEntry

ONE_DAY = timedelta(days=1)


def get_year_days(db: Session, year: int) -> list[date]:
    stmt = select(PracticeEntry.date).where(extract("year", PracticeEntry.date) == year)
    return sorted(db.scalars(stmt).all())


def get_all_days(db: Session) -> list[date]:
    stmt = select(PracticeEntry.date)
    return sorted(db.scalars(stmt).all())


def toggle_day(db: Session, day: date) -> bool:
    """Flip whether `day` is recorded. Returns the new checked state."""
    entry = db.get(PracticeEntry, day)
    if entry is None:
        db.add(PracticeEntry(date=day))
        db.commit()
        return True
    db.delete(entry)
    db.commit()
    return False


def current_streak(all_days: list[date], today: date) -> int:
    day_set = set(all_days)
    streak = 0
    cursor = today
    if cursor not in day_set:
        cursor -= ONE_DAY
    while cursor in day_set:
        streak += 1
        cursor -= ONE_DAY
    return streak


def best_streak(all_days: list[date]) -> int:
    best = run = 0
    prev: date | None = None
    for day in sorted(all_days):
        run = run + 1 if prev and day - prev == ONE_DAY else 1
        best = max(best, run)
        prev = day
    return best


def year_percent(recorded: int, year: int, today: date) -> int | None:
    if year < today.year:
        elapsed = 366 if _is_leap(year) else 365
    elif year > today.year:
        return None
    else:
        elapsed = (today - date(year, 1, 1)).days + 1
    if elapsed <= 0:
        return None
    return round(recorded / elapsed * 100)


def _is_leap(year: int) -> bool:
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
